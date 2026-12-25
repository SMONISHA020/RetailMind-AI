from django.urls import path

from . import views

urlpatterns = [
    path("chat/", views.chat),
    path("conversations/", views.conversations),
    path("conversations/<str:conversation_id>/", views.conversation_detail),
    path("status/", views.agent_status),
    path("workflow/", views.workflow),
]
