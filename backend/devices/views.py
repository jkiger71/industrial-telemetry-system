import json
import os
import paho.mqtt.publish as publish
from django.core.cache import cache
from rest_framework import generics
from .models import DeviceConfig
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import DeviceConfigSerializer, WifiProvisionSerializer

class WifiConfigView(APIView):
    """
    Validates Wi-Fi credentials and relays them over MQTT to the USB gateway
    without storing them in PostgreSQL.
    """
    def post(self, request):
        status_data = cache.get("pico_hardware_status") or {
            "connected": False,
            "transport": None,
        }
        if(not status_data.get("connected") or status_data.get("transport") != "USB"):
            return Response(
                {"detail": "Pico W must be connected via USB to configure Wi-Fi."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = WifiProvisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        broker_host = os.environ.get("MQTT_BROKER_HOST", "mqtt-broker")
        try:
            publish.single(
                topic="telemetry/wifi_provision",
                payload=json.dumps(serializer.validated_data),
                hostname=broker_host,
                port=1883,
                retain=False,  # Crucial: do NOT retain credentials on the broker
            )
        except Exception as e:
            return Response(
                {"detail": f"Failed to reach MQTT gateway: {e}"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {"detail": "Wi-Fi credentials sent to gateway."},
            status=status.HTTP_200_OK,
        )


class DeviceConfigView(generics.RetrieveUpdateAPIView):
    """
    Singleton endpoint for reading (GET) and updating (PATCH/PUT) device settings.
    Automatically creates the default configuration row if none exists yet.
    """
    serializer_class = DeviceConfigSerializer

    def get_object(self):
        config, _ = DeviceConfig.objects.get_or_create(pk=1)
        return config

    def perform_update(self, serializer):
        config = serializer.save()

        # 1. Clear Redis cache so telemetry_bridge picks up new offsets/thresholds immediately
        cache.delete("device_config")

        # 2. Notify simulator/gateway of new sample_rate & source_mode via MQTT
        broker_host = os.environ.get("MQTT_BROKER_HOST", "mqtt-broker")
        try:
            publish.single(
                topic="telemetry/control",
                payload=json.dumps({
                    "source_mode": config.source_mode,
                    "sample_rate": config.sample_rate,
                }),
                hostname=broker_host,
                port=1883,
                retain=True,
            )
        except Exception as e:
            print(f"Warning: Failed to publish control update to MQTT: {e}")

class HardwareStatusView(APIView):
    def get(self, request):
        status_data = cache.get("pico_hardware_status") or {
            "connected": False,
            "transport": None,
        }
        return Response(status_data)
