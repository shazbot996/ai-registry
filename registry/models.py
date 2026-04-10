from django.db import models
from django.conf import settings


class TimeStampedModel(models.Model):
    """
    Abstract base class that provides self-updating created_at and updated_at fields.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Vendor(TimeStampedModel):
    """
    The company providing the software (e.g., Microsoft, Salesforce, Google).
    """
    name = models.CharField(max_length=255, unique=True)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    logo_url = models.URLField(
        blank=True,
        help_text="URL to the vendor's logo image"
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class AIModelProvider(TimeStampedModel):
    """
    The organization that created/provides an AI model (e.g., OpenAI, Anthropic, Google).
    Separate from Vendor because a software vendor may use models from multiple providers.
    """
    name = models.CharField(max_length=255, unique=True)
    website = models.URLField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = "AI Model Provider"
        verbose_name_plural = "AI Model Providers"

    def __str__(self):
        return self.name


class AIModel(TimeStampedModel):
    """
    A specific AI model (e.g., GPT-4, Claude 3.5 Sonnet, Gemini Pro).
    Stored as data rather than choices for flexibility as new models emerge.
    """
    name = models.CharField(
        max_length=255,
        help_text="Model name (e.g., GPT-4, Claude 3.5 Sonnet)"
    )
    provider = models.ForeignKey(
        AIModelProvider,
        on_delete=models.PROTECT,
        related_name='models'
    )
    version = models.CharField(
        max_length=100,
        blank=True,
        help_text="Version identifier if applicable"
    )
    is_proprietary = models.BooleanField(
        default=False,
        help_text="True if this is a proprietary/unknown model"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about this model's capabilities or limitations"
    )

    class Meta:
        ordering = ['provider__name', 'name']
        unique_together = ['provider', 'name', 'version']
        verbose_name = "AI Model"
        verbose_name_plural = "AI Models"

    def __str__(self):
        if self.version:
            return f"{self.name} ({self.version}) - {self.provider.name}"
        return f"{self.name} - {self.provider.name}"


class Application(TimeStampedModel):
    """
    A software product that may contain AI capabilities (e.g., Office 365, Zoom, Salesforce).
    """
    name = models.CharField(max_length=255)
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.PROTECT,
        related_name='applications'
    )
    description = models.TextField(blank=True)
    website = models.URLField(
        blank=True,
        help_text="Product website or documentation URL"
    )
    version = models.CharField(
        max_length=100,
        blank=True,
        help_text="Current version being tracked"
    )

    class LicenseType(models.TextChoices):
        PER_SEAT = 'per_seat', 'Per Seat'
        ENTERPRISE = 'enterprise', 'Enterprise'
        USAGE_BASED = 'usage_based', 'Usage Based'
        FREE = 'free', 'Free'
        FREEMIUM = 'freemium', 'Freemium'
        OTHER = 'other', 'Other'

    license_type = models.CharField(
        max_length=20,
        choices=LicenseType.choices,
        default=LicenseType.OTHER,
        help_text="General licensing model for this application"
    )

    class DataRole(models.TextChoices):
        NONE = 'none', 'None'
        SOR = 'sor', 'System of Record'
        ADS = 'ads', 'Authoritative Data Source'
        AG = 'ag', 'Aggregator'
        SOR_ADS = 'sor_ads', 'System of Record & Authoritative Data Source'

    data_role = models.CharField(
        max_length=10,
        choices=DataRole.choices,
        default=DataRole.NONE,
        help_text="Data governance classification: SOR is the authoritative source, ADS has reliable data, AG aggregates from multiple sources"
    )

    class Meta:
        ordering = ['vendor__name', 'name']
        unique_together = ['vendor', 'name']

    def __str__(self):
        return f"{self.name} ({self.vendor.name})"


class BusinessUnit(TimeStampedModel):
    """
    Internal divisions using the software (e.g., Marketing, HR, Engineering).
    Supports hierarchy via optional parent relationship.
    """
    name = models.CharField(max_length=255)
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Short code for the business unit (e.g., MKT, HR, ENG)"
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        help_text="Parent business unit for hierarchical organization"
    )
    description = models.TextField(blank=True)
    contact_email = models.EmailField(
        blank=True,
        help_text="Primary contact email for this business unit"
    )

    class Meta:
        ordering = ['name']
        verbose_name = "Business Unit"
        verbose_name_plural = "Business Units"

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name

    def get_full_path(self):
        """Returns the full hierarchical path (e.g., 'Corp > Tech > Engineering')"""
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name


class Tag(TimeStampedModel):
    """
    A tag for categorizing or flagging AI Capabilities (e.g., 'Council Verified', 'High Risk').
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    # Using Bootstrap color names for simplicity in templates
    color = models.CharField(
        max_length=20,
        default='secondary',
        help_text="Bootstrap color name for the badge (e.g., primary, success, danger)"
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class AICapability(TimeStampedModel):
    """
    The star model - represents a specific AI feature inside an Application.
    Examples: "Zoom Meeting Summary", "Salesforce Einstein Email Gen", "Copilot in Word"
    """
    name = models.CharField(
        max_length=255,
        help_text="Name of the AI capability (e.g., 'Meeting Summary', 'Email Generator')"
    )
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='ai_capabilities'
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of what this AI capability does"
    )
    availability_and_licensing = models.TextField(
        blank=True,
        help_text="Description of how to acquire this capability (e.g., included in E5, requires add-on)"
    )

    # --- Taxonomy Fields ---
    class Modality(models.TextChoices):
        TEXT = 'text', 'Text'
        IMAGE = 'image', 'Image'
        AUDIO = 'audio', 'Audio'
        VIDEO = 'video', 'Video'
        CODE = 'code', 'Code'
        MULTIMODAL = 'multimodal', 'Multimodal'

    modality = models.CharField(
        max_length=20,
        choices=Modality.choices,
        help_text="Primary data type this capability works with"
    )

    class FunctionType(models.TextChoices):
        GENERATION = 'generation', 'Generation'
        SUMMARIZATION = 'summarization', 'Summarization'
        CLASSIFICATION = 'classification', 'Classification'
        EXTRACTION = 'extraction', 'Extraction'
        CHATBOT = 'chatbot', 'Chatbot/Conversational'
        SEARCH = 'search', 'Search/Retrieval'
        TRANSLATION = 'translation', 'Translation'
        ANALYSIS = 'analysis', 'Analysis'
        OTHER = 'other', 'Other'

    function_type = models.CharField(
        max_length=20,
        choices=FunctionType.choices,
        help_text="Primary function this capability performs"
    )

    underlying_model = models.ForeignKey(
        AIModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='capabilities',
        help_text="The AI model powering this capability (if known)"
    )
    tags = models.ManyToManyField('Tag', blank=True, related_name='capabilities')

    class Hosting(models.TextChoices):
        SAAS = 'saas', 'SaaS / Cloud'
        ON_PREM = 'on_prem', 'On-Premises'
        HYBRID = 'hybrid', 'Hybrid'
        UNKNOWN = 'unknown', 'Unknown'

    hosting = models.CharField(
        max_length=20,
        choices=Hosting.choices,
        default=Hosting.UNKNOWN,
        help_text="Where the AI processing occurs"
    )

    # --- Governance Fields ---
    data_retention_policy = models.TextField(
        blank=True,
        help_text="Description of how the vendor handles/retains data sent to this capability"
    )
    is_native = models.BooleanField(
        default=True,
        help_text="True if built into the application; False if it's an add-on/extension"
    )

    # --- Crowd-Sourcing / Verification Fields ---
    class VerificationStatus(models.TextChoices):
        UNVERIFIED = 'unverified', 'Unverified'
        COMMUNITY_FLAGGED = 'community_flagged', 'Community Flagged'
        COUNCIL_VERIFIED = 'council_verified', 'Council Verified'

    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.UNVERIFIED,
        help_text="Current verification status of this capability's information"
    )
    last_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When this capability was last verified by the council"
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_capabilities',
        help_text="User who submitted this capability"
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_capabilities',
        help_text="Council member who verified this capability"
    )

    class Meta:
        ordering = ['application__name', 'name']
        verbose_name = "AI Capability"
        verbose_name_plural = "AI Capabilities"
        unique_together = ['application', 'name']

    def __str__(self):
        return f"{self.application.name}: {self.name}"

    @property
    def requires_additional_license(self):
        """
        Infers from the licensing text whether an additional license is likely required.
        This is a proxy for the AI agent which expects this boolean attribute.
        """
        if not self.availability_and_licensing:
            return False
        
        licensing_text = self.availability_and_licensing.lower()
        keywords = ['add-on', 'requires', 'premium', 'separate', 'additional license']
        return any(keyword in licensing_text for keyword in keywords)


class CapabilityUsage(TimeStampedModel):
    """
    Tracks how a specific BusinessUnit is using a specific AICapability.
    This is the many-to-many relationship with additional fields.
    (Named CapabilityUsage instead of Deployment for clarity)
    """
    capability = models.ForeignKey(
        AICapability,
        on_delete=models.CASCADE,
        related_name='usages'
    )
    business_unit = models.ForeignKey(
        BusinessUnit,
        on_delete=models.CASCADE,
        related_name='capability_usages'
    )

    class RiskLevel(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    risk_level = models.CharField(
        max_length=20,
        choices=RiskLevel.choices,
        default=RiskLevel.MEDIUM,
        help_text="Assessed risk level for this usage"
    )

    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        CONDITIONAL = 'conditional', 'Conditionally Approved'

    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
        help_text="Council approval status for this usage"
    )

    business_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_capability_usages',
        help_text="Person responsible for this usage"
    )
    use_case_description = models.TextField(
        help_text="Specific description of how this business unit uses this capability"
    )
    conditions = models.TextField(
        blank=True,
        help_text="Conditions or restrictions if conditionally approved"
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When this usage was approved"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_capability_usages',
        help_text="Council member who approved this usage"
    )

    class Meta:
        ordering = ['business_unit__name', 'capability__name']
        verbose_name = "Capability Usage"
        verbose_name_plural = "Capability Usages"
        unique_together = ['capability', 'business_unit']

    def __str__(self):
        return f"{self.business_unit.name} using {self.capability.name}"