from django.urls import path
from .api_views import ChatAPIView, ChatSessionListView, ChatSessionDetailView

urlpatterns = [
    path('chat/', ChatAPIView.as_view(), name='assistant-chat'),
    path('sessions/', ChatSessionListView.as_view(), name='assistant-sessions'),
    path('sessions/<int:session_id>/', ChatSessionDetailView.as_view(), name='assistant-session-detail'),
]
