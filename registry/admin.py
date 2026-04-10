from django.contrib import admin
from .models import (
    Vendor,
    AIModelProvider,
    AIModel,
    Application,
    BusinessUnit,
    AICapability,
    Tag,
    CapabilityUsage,
)


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'website', 'created_at']
    search_fields = ['name']
    ordering = ['name']


@admin.register(AIModelProvider)
class AIModelProviderAdmin(admin.ModelAdmin):
    list_display = ['name', 'website', 'created_at']
    search_fields = ['name']
    ordering = ['name']


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'provider', 'version', 'is_proprietary', 'created_at']
    list_filter = ['provider', 'is_proprietary']
    search_fields = ['name', 'provider__name']
    ordering = ['provider__name', 'name']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'license_type', 'data_role', 'version', 'created_at']
    list_filter = ['vendor', 'license_type', 'data_role']
    search_fields = ['name', 'vendor__name']
    ordering = ['vendor__name', 'name']


@admin.register(BusinessUnit)
class BusinessUnitAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'parent', 'contact_email', 'created_at']
    list_filter = ['parent']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'description']
    search_fields = ['name']
    ordering = ['name']


@admin.register(AICapability)
class AICapabilityAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'application',
        'modality',
        'function_type',
        'hosting',
        'verification_status',
        'is_native',
    ]
    list_filter = [
        'modality',
        'function_type',
        'hosting',
        'verification_status',
        'is_native',
        'application__vendor',
    ]
    search_fields = ['name', 'application__name', 'description']
    raw_id_fields = ['underlying_model', 'submitted_by', 'verified_by']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        (None, {
            'fields': ('name', 'application', 'description', 'availability_and_licensing')
        }),
        ('Taxonomy', {
            'fields': ('modality', 'function_type', 'underlying_model', 'hosting', 'tags')
        }),
        ('Governance', {
            'fields': ('data_retention_policy', 'is_native')
        }),
        ('Verification', {
            'fields': (
                'verification_status',
                'last_verified_at',
                'submitted_by',
                'verified_by',
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CapabilityUsage)
class CapabilityUsageAdmin(admin.ModelAdmin):
    list_display = [
        'capability',
        'business_unit',
        'risk_level',
        'approval_status',
        'business_owner',
        'approved_at',
    ]
    list_filter = ['risk_level', 'approval_status', 'business_unit']
    search_fields = [
        'capability__name',
        'business_unit__name',
        'use_case_description',
    ]
    raw_id_fields = ['capability', 'business_owner', 'approved_by']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        (None, {
            'fields': ('capability', 'business_unit', 'use_case_description')
        }),
        ('Risk & Approval', {
            'fields': (
                'risk_level',
                'approval_status',
                'conditions',
                'approved_at',
                'approved_by',
            )
        }),
        ('Ownership', {
            'fields': ('business_owner',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
