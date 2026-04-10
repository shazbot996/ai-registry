import os

def environment(request):
    """
    Adds environment-specific context variables to all templates.
    """
    return {
        # Use the same logic as settings.py for consistency. This makes an explicit
        # DJANGO_ENV variable the primary check for a production environment.
        'IS_PRODUCTION': os.environ.get('DJANGO_ENV') == 'production' or bool(os.environ.get('K_SERVICE') or os.environ.get('CLOUD_RUN_JOB'))
    }