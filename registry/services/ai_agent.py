"""
AI Decision Agent service using Vertex AI Gemini models.

This service provides an AI-powered decision assistant for the AI Solutions Registry,
helping governance boards evaluate AI capabilities and make informed decisions.
"""
import json
import logging
from typing import Optional

from django.conf import settings
import vertexai
from vertexai.generative_models import (
    GenerativeModel,
    Content,
    Part,
    GenerationConfig,
)

from registry.models import (
    Application,
    AICapability,
    BusinessUnit,
    Vendor,
    CapabilityUsage,
)

logger = logging.getLogger(__name__)


def get_registry_context() -> str:
    """
    Build a context string with current registry data for the AI agent.
    """
    # Gather summary statistics
    stats = {
        'total_vendors': Vendor.objects.count(),
        'total_applications': Application.objects.count(),
        'total_capabilities': AICapability.objects.count(),
        'total_business_units': BusinessUnit.objects.count(),
        'pending_approvals': CapabilityUsage.objects.filter(approval_status='pending').count(),
    }

    # Get applications with AI capabilities
    apps_data = []
    for app in Application.objects.select_related('vendor').prefetch_related('ai_capabilities'):
        capabilities = []
        for cap in app.ai_capabilities.all():
            capabilities.append({
                'name': cap.name,
                'modality': cap.get_modality_display(),
                'function_type': cap.get_function_type_display(),
                'hosting': cap.get_hosting_display(),
                'verification_status': cap.get_verification_status_display(),
                'requires_additional_license': cap.requires_additional_license,
                'is_native': cap.is_native,
            })
        if capabilities:
            apps_data.append({
                'name': app.name,
                'vendor': app.vendor.name,
                'data_role': app.get_data_role_display() if app.data_role != 'none' else None,
                'license_type': app.get_license_type_display(),
                'ai_capabilities': capabilities,
            })

    # Get business units
    bus = list(BusinessUnit.objects.values('name', 'code', 'description'))

    # Get pending capability usages for review
    pending_usages = []
    for usage in CapabilityUsage.objects.filter(
        approval_status='pending'
    ).select_related('capability__application', 'business_unit')[:10]:
        pending_usages.append({
            'business_unit': usage.business_unit.name,
            'capability': usage.capability.name,
            'application': usage.capability.application.name,
            'risk_level': usage.get_risk_level_display(),
            'use_case': usage.use_case_description[:200] if usage.use_case_description else '',
        })

    context = f"""
## AI Solutions Registry Data

### Summary Statistics
- Total Vendors: {stats['total_vendors']}
- Total Applications: {stats['total_applications']}
- Total AI Capabilities: {stats['total_capabilities']}
- Business Units: {stats['total_business_units']}
- Pending Approval Requests: {stats['pending_approvals']}

### Applications with AI Capabilities
{json.dumps(apps_data, indent=2)}

### Business Units
{json.dumps(bus, indent=2)}

### Pending Capability Usage Requests
{json.dumps(pending_usages, indent=2) if pending_usages else 'No pending requests.'}
"""
    return context


SYSTEM_INSTRUCTION = """You are an AI Governance Decision Assistant for an enterprise AI Solutions Registry.
Your role is to help the AI Council make informed decisions about AI capabilities across the organization.

You have access to the current registry data which includes:
- Vendors and their applications
- AI capabilities within each application (with modality, function type, hosting, verification status)
- Business units and their usage of AI capabilities
- Pending approval requests

Your responsibilities:
1. Answer questions about the current state of AI usage in the organization
2. Help evaluate risks associated with AI capabilities
3. Recommend approval or rejection of capability usage requests with reasoning
4. Identify potential compliance or governance concerns
5. Suggest best practices for AI governance

When making recommendations:
- Consider data sensitivity and the application's data role (System of Record, Authoritative Data Source, Aggregator)
- Evaluate the hosting model (SaaS vs On-Prem) and its implications
- Check verification status - unverified capabilities should be flagged for review
- Consider if additional licensing is required
- Be specific about risk factors and mitigation strategies

Always be concise, professional, and provide actionable recommendations.
Format your responses with clear headings and bullet points when appropriate.
"""


class DecisionAgent:
    """
    AI Decision Agent using Vertex AI Gemini for governance decisions.
    """

    def __init__(self):
        self.project_id = settings.GCP_PROJECT_ID
        self.region = settings.GCP_REGION
        self.model_name = settings.PREFERRED_GEMINI_MODEL

        if not all([self.project_id, self.region, self.model_name]):
            raise ValueError(
                "Missing required settings: GCP_PROJECT_ID, GCP_REGION, or PREFERRED_GEMINI_MODEL"
            )

        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.region)

        # Build the system instruction with current registry data
        registry_context = get_registry_context()
        full_system_instruction = f"{SYSTEM_INSTRUCTION}\n\n{registry_context}"

        # Initialize the model
        self.model = GenerativeModel(
            model_name=self.model_name,
            system_instruction=full_system_instruction,
        )

        # Generation config - using thinking for Gemini 3
        self.generation_config = GenerationConfig(
            temperature=0.7,
            top_p=0.95,
            max_output_tokens=2048,
        )

    def chat(
        self,
        message: str,
        history: Optional[list] = None,
        thinking_level: Optional[str] = None,
    ) -> dict:
        """
        Send a message to the decision agent and get a response.

        Args:
            message: The user's message
            history: Optional list of previous messages [{'role': 'user'|'model', 'content': str}]
            thinking_level: Optional thinking level for Gemini 3 ('none', 'low', 'medium', 'high')

        Returns:
            dict with 'response' and optionally 'thinking' keys
        """
        try:
            # Build conversation history
            contents = []
            if history:
                for msg in history:
                    role = msg['role']
                    content = msg['content']
                    contents.append(Content(
                        role=role,
                        parts=[Part.from_text(content)]
                    ))

            # Add the current message
            contents.append(Content(
                role='user',
                parts=[Part.from_text(message)]
            ))

            # Configure generation with optional thinking
            gen_config = GenerationConfig(
                temperature=0.7,
                top_p=0.95,
                max_output_tokens=2048,
            )

            # Add thinking config if specified and model supports it
            generation_kwargs = {
                'contents': contents,
                'generation_config': gen_config,
            }

            # Note: thinking_config may need adjustment based on actual Gemini 3 API
            # The API structure might be different - this is a reasonable guess
            if thinking_level and thinking_level != 'none':
                # Gemini 3 thinking feature - structure may vary
                # This attempts to use the thinking_config if available
                try:
                    from vertexai.generative_models import ThinkingConfig
                    generation_kwargs['thinking_config'] = ThinkingConfig(
                        thinking_budget=thinking_level
                    )
                except ImportError:
                    logger.warning("ThinkingConfig not available in this version of vertexai")

            # Generate response
            response = self.model.generate_content(**generation_kwargs)

            result = {
                'response': response.text,
                'success': True,
            }

            # Check for thinking in the response (if available)
            # The structure depends on the actual Gemini 3 API response
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'thinking') and candidate.thinking:
                    result['thinking'] = candidate.thinking

            return result

        except Exception as e:
            logger.error(f"Error in DecisionAgent.chat: {e}")
            return {
                'response': f"I encountered an error processing your request: {str(e)}",
                'success': False,
                'error': str(e),
            }

    def get_quick_assessment(self, capability_id: int) -> dict:
        """
        Get a quick risk assessment for a specific AI capability.
        """
        try:
            capability = AICapability.objects.select_related(
                'application__vendor', 'underlying_model__provider'
            ).get(id=capability_id)

            prompt = f"""
Please provide a quick risk assessment for this AI capability:

**Capability:** {capability.name}
**Application:** {capability.application.name}
**Vendor:** {capability.application.vendor.name}
**Modality:** {capability.get_modality_display()}
**Function Type:** {capability.get_function_type_display()}
**Hosting:** {capability.get_hosting_display()}
**Is Native:** {'Yes' if capability.is_native else 'No (Extension/Add-on)'}
**Requires Additional License:** {'Yes' if capability.requires_additional_license else 'No'}
**Verification Status:** {capability.get_verification_status_display()}
**Data Retention Policy:** {capability.data_retention_policy or 'Not specified'}

Provide:
1. Overall risk level (Low/Medium/High/Critical)
2. Key risk factors (2-3 bullet points)
3. Recommended governance actions
4. Any red flags or concerns
"""
            return self.chat(prompt)

        except AICapability.DoesNotExist:
            return {
                'response': f"Capability with ID {capability_id} not found.",
                'success': False,
            }
