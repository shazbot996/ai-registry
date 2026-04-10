"""
Management command to enrich existing data with best-guess values.
"""
from django.core.management.base import BaseCommand
from registry.models import AICapability

class Command(BaseCommand):
    help = 'Enriches AI Capability data with best-guess values for blank fields.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data enrichment process...'))

        enriched_count = 0
        capabilities = AICapability.objects.all()
        total_capabilities = capabilities.count()

        for capability in capabilities:
            # Note: We save inside each enrichment function if a change is made.
            updated_function = self.enrich_function_type(capability)
            updated_description = self.enrich_description(capability)

            if updated_function or updated_description:
                enriched_count += 1
                # The save is now handled within the enrichment functions themselves
                # to support many-to-many relationships which require an ID first.

        self.stdout.write(
            self.style.SUCCESS(
                f'Enrichment complete. {enriched_count} of {total_capabilities} capabilities were enriched.'
            )
        )

    def enrich_description(self, capability: AICapability) -> bool:
        """
        Generates a description if it is blank.
        Returns True if the capability was updated, False otherwise.
        """
        if capability.description:
            return False

        new_description = (
            f"{capability.name} is a feature within the application "
            f"'{capability.application.name}' that provides "
            f"{capability.get_function_type_display()} functionality."
        )
        capability.description = new_description
        capability.save()
        self.stdout.write(
            f"  Updated '{capability.name}': generated new description."
        )
        return True

    def enrich_function_type(self, capability: AICapability) -> bool:
        """
        Infers and sets the function_type based on the capability's name if it's 'other'.
        Returns True if the capability was updated, False otherwise.
        """
        if capability.function_type != AICapability.FunctionType.OTHER:
            return False

        name_lower = capability.name.lower()
        original_function_type = capability.function_type
        new_function_type = None

        if 'summary' in name_lower or 'summarization' in name_lower:
            new_function_type = AICapability.FunctionType.SUMMARIZATION
        elif 'chat' in name_lower or 'conversational' in name_lower:
            new_function_type = AICapability.FunctionType.CHATBOT
        elif 'generate' in name_lower or 'generation' in name_lower:
            new_function_type = AICapability.FunctionType.GENERATION
        elif 'classify' in name_lower or 'classification' in name_lower:
            new_function_type = AICapability.FunctionType.CLASSIFICATION
        elif 'extract' in name_lower or 'extraction' in name_lower:
            new_function_type = AICapability.FunctionType.EXTRACTION
        elif 'search' in name_lower or 'retrieval' in name_lower:
            new_function_type = AICapability.FunctionType.SEARCH
        elif 'translate' in name_lower or 'translation' in name_lower:
            new_function_type = AICapability.FunctionType.TRANSLATION
        elif 'analyze' in name_lower or 'analysis' in name_lower:
            new_function_type = AICapability.FunctionType.ANALYSIS

        if new_function_type and new_function_type != original_function_type:
            capability.function_type = new_function_type
            capability.save()
            self.stdout.write(
                f"  Updated '{capability.name}': function_type set to '{new_function_type.label}'"
            )
            return True

        return False