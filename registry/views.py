import json
import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q, Prefetch
from django.conf import settings
from django.contrib import messages

from .models import (
    Vendor,
    Application,
    AICapability,
    BusinessUnit,
    CapabilityUsage,
    Tag,
    AIModel,
    AIModelProvider,
)
from .forms import (
    ApplicationForm,
    AICapabilityFormSet,
)

logger = logging.getLogger(__name__)


from django.core.paginator import Paginator

def home(request):
    """
    Dashboard view showing a grouped table of vendors, applications, and capabilities.
    """
    all_vendors = Vendor.objects.prefetch_related(
        Prefetch('applications', queryset=Application.objects.order_by('name')),
        Prefetch('applications__ai_capabilities', queryset=AICapability.objects.select_related('underlying_model__provider').order_by('name')),
    ).order_by('name')

    # Calculate rowspans correctly, ensuring every app gets at least one row.
    for vendor in all_vendors:
        vendor.row_count = 0
        for app in vendor.applications.all():
            # An app gets 1 row for its name, or more if it has many capabilities.
            app.row_count = max(app.ai_capabilities.count(), 1)
            vendor.row_count += app.row_count

    # Paginate the list of vendors
    paginator = Paginator(all_vendors, 100) # Show 100 vendors per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'title': 'AI Solutions Matrix',
        'page_obj': page_obj, # Pass the page object to the template
    }
    return render(request, 'registry/home.html', context)


def decision_agent(request):
    """
    AI Decision Agent chat interface for governance decisions.
    """
    # Get all capabilities for the quick assessment dropdown
    capabilities = AICapability.objects.select_related(
        'application__vendor'
    ).order_by('application__name', 'name')

    context = {
        'title': 'AI Decision Agent',
        'capabilities': capabilities,
        'model_name': settings.PREFERRED_GEMINI_MODEL or 'Not configured',
        'project_id': settings.GCP_PROJECT_ID or 'Not configured',
    }
    return render(request, 'registry/decision_agent.html', context)


@require_http_methods(["POST"])
def agent_chat(request):
    """
    API endpoint for the decision agent chat.
    Accepts POST with JSON body: {message: str, history: list, thinking_level: str}
    """
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        history = data.get('history', [])
        thinking_level = data.get('thinking_level', 'none')

        if not message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        # Import here to avoid startup errors if Vertex AI isn't configured
        from .services.ai_agent import DecisionAgent

        agent = DecisionAgent()
        result = agent.chat(
            message=message,
            history=history,
            thinking_level=thinking_level,
        )

        return JsonResponse(result)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=500)
    except Exception as e:
        logger.exception("Error in agent_chat")
        return JsonResponse({
            'error': f'An error occurred: {str(e)}',
            'success': False,
        }, status=500)


@require_http_methods(["POST"])
def agent_assess_capability(request):
    """
    API endpoint to get a quick assessment of a specific capability.
    """
    try:
        data = json.loads(request.body)
        capability_id = data.get('capability_id')

        if not capability_id:
            return JsonResponse({'error': 'capability_id is required'}, status=400)

        from .services.ai_agent import DecisionAgent

        agent = DecisionAgent()
        result = agent.get_quick_assessment(capability_id=int(capability_id))

        return JsonResponse(result)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.exception("Error in agent_assess_capability")
        return JsonResponse({
            'error': f'An error occurred: {str(e)}',
            'success': False,
        }, status=500)


def application_edit(request, pk=None):
    """
    Create or edit an Application with inline AI Capabilities and Licenses.
    """    
    if pk:
        application = get_object_or_404(
            Application.objects.prefetch_related('ai_capabilities__tags'), 
            pk=pk
        )
        title = f'Edit Application: {application.name}'
        is_new = False
    else:
        application = None
        title = 'New Application'
        is_new = True

    if request.method == 'POST':
        form = ApplicationForm(request.POST, instance=application)
        capability_formset = AICapabilityFormSet(
            request.POST,
            instance=application,
            prefix='capabilities'
        )

        if form.is_valid() and capability_formset.is_valid():
            application = form.save()
            capability_formset.save()

            if is_new:
                messages.success(request, f'Application "{application.name}" created successfully.')
            else:
                messages.success(request, f'Application "{application.name}" updated successfully.')

            return redirect('registry:application_edit', pk=application.pk)
        else:
            # If formsets invalid, show errors
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ApplicationForm(instance=application)
        capability_formset = AICapabilityFormSet(
            instance=application,
            prefix='capabilities'
        )

    # Get all vendors and AI models for dropdowns
    vendors = Vendor.objects.all().order_by('name')
    ai_models = AIModel.objects.select_related('provider').order_by('provider__name', 'name')
    all_tags = Tag.objects.all()
    business_units = BusinessUnit.objects.all().order_by('name')

    context = {
        'title': title,
        'form': form,
        'capability_formset': capability_formset,
        'application': application,
        'is_new': is_new,
        'vendors': vendors,
        'ai_models': ai_models,
        'all_tags': all_tags,
        'business_units': business_units,
    }
    return render(request, 'registry/application_edit.html', context)


def application_delete(request, pk):
    """
    Delete an application.
    """
    application = get_object_or_404(Application, pk=pk)

    if request.method == 'POST':
        name = application.name
        application.delete()
        messages.success(request, f'Application "{name}" deleted successfully.')
        return redirect('registry:home')

    context = {
        'title': f'Delete Application: {application.name}',
        'application': application,
    }
    return render(request, 'registry/application_delete.html', context)


def schema_view(request):
    """
    Displays the database schema and provides tools for data ingestion.
    """
    context = {'title': 'Data Schema & Ingestion'}
    return render(request, 'registry/schema.html', context)


def reloader_view(request):
    """
    Provides a UI to clear the database and reload it from a seed_data.json file.
    """
    context = {'title': 'Database Reloader'}

    if request.method == 'POST':
        if 'clear_data' in request.POST:
            try:
                # Delete in an order that respects foreign key constraints
                CapabilityUsage.objects.all().delete()
                AICapability.objects.all().delete()
                Application.objects.all().delete()
                AIModel.objects.all().delete()
                Vendor.objects.all().delete()
                AIModelProvider.objects.all().delete()
                BusinessUnit.objects.all().delete()
                Tag.objects.all().delete()
                messages.success(request, 'All database records have been cleared successfully.')
            except Exception as e:
                logger.error(f"Error clearing database: {e}")
                messages.error(request, f'An error occurred while clearing the database: {e}')
            return redirect('registry:reloader')

        elif 'load_data' in request.POST and request.FILES.get('seed_file'):
            seed_file = request.FILES['seed_file']
            if not seed_file.name.endswith('.json'):
                messages.error(request, 'Invalid file type. Please upload a .json file.')
                return redirect('registry:reloader')

            try:
                data = json.load(seed_file)
                
                # Re-create the data from the uploaded JSON
                # This logic should mirror your `seed_data` management command
                
                # Simple models first
                for provider_data in data.get('ai_model_providers', []):
                    AIModelProvider.objects.get_or_create(**provider_data)
                
                for vendor_data in data.get('vendors', []):
                    Vendor.objects.get_or_create(**vendor_data)

                for bu_data in data.get('business_units', []):
                    # Handle potential parent relationships if needed in the future
                    BusinessUnit.objects.get_or_create(code=bu_data['code'], defaults=bu_data)

                # Models with dependencies
                for model_data in data.get('ai_models', []):
                    provider = AIModelProvider.objects.get(name=model_data.pop('provider'))
                    AIModel.objects.get_or_create(provider=provider, **model_data)

                for app_data in data.get('applications', []):
                    vendor = Vendor.objects.get(name=app_data.pop('vendor'))
                    Application.objects.get_or_create(vendor=vendor, name=app_data['name'], defaults=app_data)

                # AI Capabilities with dependencies
                for cap_data in data.get('ai_capabilities', []):
                    app_name = cap_data.pop('application')
                    model_name = cap_data.pop('underlying_model', None)
                    # These fields are no longer in the model but might be in old seed files
                    cap_data.pop('data_retention_policy', None)
                    cap_data.pop('is_native', None)
                    cap_data.pop('verification_status', None)
                    cap_data.pop('tiers', None)

                    application = Application.objects.get(name=app_name)
                    underlying_model = None
                    if model_name:
                        try:
                            underlying_model = AIModel.objects.get(name=model_name)
                        except AIModel.DoesNotExist:
                            logger.warning(f"AIModel '{model_name}' not found for capability '{cap_data['name']}'.")

                    AICapability.objects.get_or_create(
                        application=application,
                        name=cap_data['name'],
                        defaults={**cap_data, 'underlying_model': underlying_model}
                    )

                messages.success(request, 'Successfully loaded data from the uploaded seed file.')

            except json.JSONDecodeError:
                messages.error(request, 'Invalid JSON file. Could not parse the data.')
            except Exception as e:
                logger.exception("Error loading seed data from upload")
                messages.error(request, f'An error occurred while loading data: {e}')
            
            return redirect('registry:reloader')

    return render(request, 'registry/reloader.html', context)


def schema_view(request):
    """
    Displays the database schema and provides tools for data ingestion.
    """
    context = {'title': 'Data Schema & Ingestion'}
    return render(request, 'registry/schema.html', context)
