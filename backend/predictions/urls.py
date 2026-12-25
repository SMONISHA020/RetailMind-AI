from django.urls import path

from . import views

urlpatterns = [
    path('sales-forecast/', views.sales_forecast),
    path('customer-segments/', views.customer_segments),
    path('churn-predictions/', views.churn_predictions),
    path('model-performance/', views.model_performance),
]
