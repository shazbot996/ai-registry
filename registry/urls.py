"""
URL configuration for the registry application.
"""
from django.urls import path
from . import views

app_name = 'registry'

urlpatterns = [
    path('', views.home, name='home'),
    path('agent/', views.decision_agent, name='decision_agent'),
    path('api/agent/chat/', views.agent_chat, name='agent_chat'),
    path('api/agent/assess/', views.agent_assess_capability, name='agent_assess'),
    # Application CRUD
    path('application/new/', views.application_edit, name='application_new'),
    path('application/<int:pk>/', views.application_edit, name='application_edit'),
    path('application/<int:pk>/delete/', views.application_delete, name='application_delete'),
    path('schema/', views.schema_view, name='schema'),
    path('reloader/', views.reloader_view, name='reloader'),
]
