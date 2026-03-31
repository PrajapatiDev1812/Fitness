from django.urls import path
from .api_views import ChatAPIView

urlpatterns = [
    path('chat/', ChatAPIView.as_view(), name='assistant-chat'),
]
