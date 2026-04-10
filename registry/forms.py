"""
Forms for the AI Solutions Registry application.
"""
from django import forms
from django.forms import inlineformset_factory

from .models import (
    Vendor,
    Application,
    AICapability,
    AIModel,
    Tag,
    BusinessUnit,
)


class ApplicationForm(forms.ModelForm):
    """Form for editing Application details."""

    class Meta:
        model = Application
        fields = [
            'name',
            'vendor',
            'description',
            'website',
            'version',
            'license_type',
            'data_role',
        ]
        # Widgets will be handled by a form template filter for consistency


class AICapabilityForm(forms.ModelForm):
    """Form for editing AI Capability details."""

    class Meta:
        model = AICapability
        fields = [
            'name',
            'tags',
            'description',
            'modality',
            'function_type',
            'underlying_model',
            'hosting',
            'availability_and_licensing',
        ]
        widgets = {
            'tags': forms.CheckboxSelectMultiple,
            'description': forms.Textarea(attrs={'rows': 6}),
            'availability_and_licensing': forms.Textarea(attrs={'rows': 6}),
        }


# Inline formsets for editing related objects


AICapabilityFormSet = inlineformset_factory(


    Application,


    AICapability,


    form=AICapabilityForm,


    extra=1,


    can_delete=True,


    can_delete_extra=True,


)
