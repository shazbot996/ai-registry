"""
URL configuration for config project.
"""
from django.contrib import admin
from django.conf import settings
from django.urls import path, re_path, include
from django.contrib.auth.views import LoginView, LogoutView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from django.views.generic import RedirectView, TemplateView
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Redirect requests for /favicon.ico to the static file.
    re_path(r'^favicon\.ico$', RedirectView.as_view(url=settings.STATIC_URL + 'favicon.ico')),

    # Home page - include registry URLs at root with namespace
    path('', include('registry.urls', namespace='registry')),

    # Admin site
    path('admin/', admin.site.urls),

    # --- API URLs (to be expanded with DRF viewsets) ---

    # DRF Spectacular (OpenAPI Schema)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # This allows the DRF browsable API to have login/logout buttons
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]