from django.urls import path
from .views import DeviceConfigView, WifiConfigView, HardwareStatusView

urlpatterns = [
    path('config/', DeviceConfigView.as_view(), name='device-config'),
    path('wifi/', WifiConfigView.as_view(), name='device-wifi'),
    path('status/', HardwareStatusView.as_view(), name='device-status'),
]
