"""
Management command to seed the database with initial data from JSON fixture.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from registry.models import (
    AIModelProvider,
    AIModel,
    Vendor,
    BusinessUnit,
    Application,
    AICapability,
)


class Command(BaseCommand):
    help = 'Seeds the database with initial AI Solutions Registry data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding (careful!)',
        )

    def handle(self, *args, **options):
        fixture_path = Path(__file__).resolve().parent.parent.parent / 'fixtures' / 'seed_data.json'

        if not fixture_path.exists():
            self.stderr.write(self.style.ERROR(f'Fixture file not found: {fixture_path}'))
            return

        with open(fixture_path, 'r') as f:
            data = json.load(f)

        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            self._clear_data()

        with transaction.atomic():
            self._seed_ai_model_providers(data.get('ai_model_providers', []))
            self._seed_ai_models(data.get('ai_models', []))
            self._seed_vendors(data.get('vendors', []))
            self._seed_business_units(data.get('business_units', []))
            self._seed_applications(data.get('applications', []))
            self._seed_ai_capabilities(data.get('ai_capabilities', []))

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))

    def _clear_data(self):
        """Clear all registry data in reverse dependency order."""
        AICapability.objects.all().delete()
        Application.objects.all().delete()
        BusinessUnit.objects.all().delete()
        AIModel.objects.all().delete()
        AIModelProvider.objects.all().delete()
        Vendor.objects.all().delete()
        self.stdout.write('  Cleared all existing registry data')


    def _seed_ai_model_providers(self, providers):
        """Seed AI model providers."""
        count = 0
        for provider_data in providers:
            obj, created = AIModelProvider.objects.update_or_create(
                name=provider_data['name'],
                defaults={'website': provider_data.get('website', '')}
            )
            if created:
                count += 1
        self.stdout.write(f'  AI Model Providers: {count} created, {len(providers) - count} updated')

    def _seed_ai_models(self, models):
        """Seed AI models."""
        count = 0
        for model_data in models:
            provider = AIModelProvider.objects.get(name=model_data['provider'])
            obj, created = AIModel.objects.update_or_create(
                name=model_data['name'],
                provider=provider,
                version=model_data.get('version', ''),
                defaults={
                    'is_proprietary': model_data.get('is_proprietary', False),
                    'notes': model_data.get('notes', ''),
                }
            )
            if created:
                count += 1
        self.stdout.write(f'  AI Models: {count} created, {len(models) - count} updated')

    def _seed_vendors(self, vendors):
        """Seed vendors."""
        count = 0
        for vendor_data in vendors:
            obj, created = Vendor.objects.update_or_create(
                name=vendor_data['name'],
                defaults={
                    'website': vendor_data.get('website', ''),
                    'description': vendor_data.get('description', ''),
                    'logo_url': vendor_data.get('logo_url', ''),
                }
            )
            if created:
                count += 1
        self.stdout.write(f'  Vendors: {count} created, {len(vendors) - count} updated')

    def _seed_business_units(self, units):
        """Seed business units."""
        count = 0
        for unit_data in units:
            parent = None
            if unit_data.get('parent'):
                parent = BusinessUnit.objects.get(code=unit_data['parent'])

            obj, created = BusinessUnit.objects.update_or_create(
                code=unit_data['code'],
                defaults={
                    'name': unit_data['name'],
                    'parent': parent,
                    'description': unit_data.get('description', ''),
                    'contact_email': unit_data.get('contact_email', ''),
                }
            )
            if created:
                count += 1
        self.stdout.write(f'  Business Units: {count} created, {len(units) - count} updated')

    def _seed_applications(self, applications):
        """Seed applications."""
        count = 0
        for app_data in applications:
            vendor = Vendor.objects.get(name=app_data['vendor'])

            obj, created = Application.objects.update_or_create(
                name=app_data['name'],
                vendor=vendor,
                defaults={
                    'description': app_data.get('description', ''),
                    'website': app_data.get('website', ''),
                    'version': app_data.get('version', ''),
                    'license_type': app_data.get('license_type', 'other'),
                    'data_role': app_data.get('data_role', 'none'),
                }
            )
            if created:
                count += 1
        self.stdout.write(f'  Applications: {count} created, {len(applications) - count} updated')

    def _seed_ai_capabilities(self, capabilities):
        """Seed AI capabilities."""
        count = 0
        for cap_data in capabilities:
            # Find the application
            app = Application.objects.filter(name=cap_data['application']).first()
            if not app:
                self.stdout.write(self.style.WARNING(
                    f"  Skipping capability '{cap_data['name']}': Application '{cap_data['application']}' not found"
                ))
                continue

            # Find the underlying model if specified
            underlying_model = None
            if cap_data.get('underlying_model'):
                underlying_model = AIModel.objects.filter(name=cap_data['underlying_model']).first()

            obj, created = AICapability.objects.update_or_create(
                name=cap_data['name'],
                application=app,
                defaults={
                    'description': cap_data.get('description', ''),
                    'availability_and_licensing': cap_data.get('availability_and_licensing', 'Details not yet available.'),
                    'modality': cap_data.get('modality', 'text'),
                    'function_type': cap_data.get('function_type', 'other'),
                    'underlying_model': underlying_model,
                    'hosting': cap_data.get('hosting', 'unknown'),
                    'data_retention_policy': cap_data.get('data_retention_policy', ''),
                    'is_native': cap_data.get('is_native', True),
                    'verification_status': cap_data.get('verification_status', 'unverified'),
                }
            )
            if created:
                count += 1
        self.stdout.write(f'  AI Capabilities: {count} created, {len(capabilities) - count} updated')
