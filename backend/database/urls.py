from django.urls import path

from . import views


urlpatterns = [
    path('dashboard-summary/', views.dashboard_summary),
    path('customers/', views.CustomerListCreate.as_view()),
    path('customers/<str:pk>/', views.CustomerDetail.as_view()),
    path('products/', views.ProductListCreate.as_view()),
    path('products/<str:pk>/', views.ProductDetail.as_view()),
    path('orders/', views.OrderListCreate.as_view()),
    path('orders/<str:pk>/', views.OrderDetail.as_view()),
    path('sales/', views.SaleListCreate.as_view()),
    path('sales/<str:pk>/', views.SaleDetail.as_view()),
    path('predictions/', views.PredictionListCreate.as_view()),
    path('predictions/<str:pk>/', views.PredictionDetail.as_view()),
    path('conversations/', views.AgentConversationListCreate.as_view()),
    path('conversations/<str:pk>/', views.AgentConversationDetail.as_view()),
    path('reports/', views.BusinessReportListCreate.as_view()),
    path('reports/<str:pk>/', views.BusinessReportDetail.as_view()),
]
