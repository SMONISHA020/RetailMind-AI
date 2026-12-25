from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('analytics/', views.analytics, name='analytics'),
    path('predictions/', views.predictions, name='predictions'),
    path('agents/', views.agents, name='agents'),
    path('collaboration/', views.collaboration, name='collaboration'),
    path('reports/', views.reports, name='reports'),
    path('settings/', views.settings, name='settings'),
]
