from django.contrib import admin
from django.urls import path, include
from .views import CustomLoginView, CustomLogoutView, RegisterView, DemoLoginView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/devices/',include("devices.urls")),
    path('api/telemetry/',include("telemetry.urls")),
    path('api/login/', CustomLoginView.as_view(), name='auth-login'),
    path('api/logout/', CustomLogoutView.as_view(), name='auth-logout'),
    path('api/register/', RegisterView.as_view(), name='auth-register'),
    path('api/demo/', DemoLoginView.as_view(), name='auth-demo'),
]
