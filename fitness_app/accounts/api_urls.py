from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .api_views import RegisterView, ProfileView, ProfileUpdateView
from .stats_views import GoalProgressView

urlpatterns = [
    # Authentication
    path('auth/register/', RegisterView.as_view(), name='api-register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='api-login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api-refresh'),

    # Profile
    path('profile/', ProfileView.as_view(), name='api-profile'),
    path('profile/update/', ProfileUpdateView.as_view(), name='api-profile-update'),
    path('profile/progress/', GoalProgressView.as_view(), name='api-profile-progress'),
]
