"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView
from accounts.views import custom_logout

# Swagger / drf-yasg imports
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi


# ─── Swagger Schema View ──────────────────────────────────────────

schema_view = get_schema_view(
    openapi.Info(
        title="FitAI API",
        default_version='v1',
        description="FitAI — Health & Fitness Platform API",
        contact=openapi.Contact(email="dev@fitai.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


# ─── URL Patterns ─────────────────────────────────────────────────

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),

    # Template-based views (existing)
    path('', include('tracker.urls')),
    path('accounts/', include('accounts.urls')),
    path('login/', LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', custom_logout, name='logout'),

    # ─── REST API Endpoints ───────────────────────────────────────
    path('api/', include('accounts.api_urls')),
    path('api/', include('tracker.api_urls')),
    path('api/', include('plans.api_urls')),
    path('api/assistant/', include('assistant.api_urls')),

    # ─── Swagger / API Documentation ──────────────────────────────
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
]
