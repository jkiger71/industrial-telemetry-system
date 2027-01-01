import json
import os
import paho.mqtt.client as mqtt
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.core.cache import cache
from django.core.management.base import BaseCommand
from django.utils import timezone
from devices.models import DeviceConfig
from telemetry.models import TelemetryMetric, TestRun

channel_layer = get_channel_layer()


def get_device_config():
    config = cache.get("device_config")
    if config is None:
        config, _ = DeviceConfig.objects.get_or_create(pk=1)
        cache.set("device_config", config, timeout=5)
    return config


def get_active_run_id():
    run_id = cache.get("active_test_run_id")
    if run_id is None:
        active_run = TestRun.objects.filter(is_active=True).first()
        run_id = active_run.id if active_run else 0
        cache.set("active_test_run_id", run_id, timeout=10)
    return run_id if run_id != 0 else None


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode("utf-8"))

        now = timezone.now()
        config = get_device_config()
        active_run_id = get_active_run_id()

        transport = payload.get("transport", "USB")  # "USB", "WIFI", or "SIMULATOR"

        # Always track hardware heartbeat if a real USB/Wi-Fi packet arrives
        if transport in ("USB", "WIFI"):
            cache.set("pico_hardware_status", {"connected": True, "transport": transport}, timeout=6)

        # Ignore mismatched packets so Simulator and Hardware data never mix
        if config.source_mode == "SIMULATOR" and transport != "SIMULATOR":
            return
        if config.source_mode == "HARDWARE" and transport == "SIMULATOR":
            return

        # 1. Apply configured offsets from Settings -> Offsets tab
        raw_temp = float(payload.get("temperature_c", 0.0))
        raw_rpm = float(payload.get("motor_rpm", 0.0))
        raw_humidity = float(payload.get("humidity_pct", 0.0))
        raw_light = float(payload.get("ambient_light_pct", 0.0))

        adj_temp = round(raw_temp + config.temp_offset, 2)
        adj_rpm = round(raw_rpm + config.rpm_offset, 1)
        adj_humidity = round(raw_humidity + config.humidity_offset, 1)
        adj_light = round(raw_light + config.light_offset, 1)

        # 2. Evaluate against double-ended slider thresholds in SensorControls
        anomaly = config.is_anomaly(adj_temp, adj_rpm, adj_humidity, adj_light)

        # 3. Bulk insert adjusted metrics linked to the active TestRun
        metrics_to_save = {
            "temperature_c": (adj_temp, "°C", config.temp_offset),
            "motor_rpm": (adj_rpm, "RPM", config.rpm_offset),
            "humidity_pct": (adj_humidity, "%", config.humidity_offset),
            "ambient_light_pct": (adj_light, "%", config.light_offset),
        }

        logs = [
            TelemetryMetric(
                test_run_id=active_run_id,
                timestamp=now,
                metric_name=name,
                value=val,
                unit=unit,
                offset=offset,
            )
            for name, (val, unit, offset) in metrics_to_save.items()
        ]
        TelemetryMetric.objects.bulk_create(logs)

        # 4. Update outbound payload with adjusted values + anomaly flag for Vue
        outbound_payload = {
            **payload,
            "temperature_c": adj_temp,
            "motor_rpm": adj_rpm,
            "humidity_pct": adj_humidity,
            "ambient_light_pct": adj_light,
            "anomaly_flag": 1 if anomaly else 0,
        }

        if channel_layer is not None:
            async_to_sync(channel_layer.group_send)(
                "live_telemetry",
                {
                    "type": "send_telemetry_update",
                    "payload": outbound_payload,
                },
            )
    except Exception as e:
        print(f"Error bridging telemetry message: {e}")


class Command(BaseCommand):
    help = "Bridges incoming Mosquitto MQTT packets to Django Channels and PostgreSQL"

    def handle(self, *args, **options):
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        client.on_message = on_message
        broker_ip = os.environ.get("MQTT_BROKER_HOST", "mqtt-broker")
        client.connect(broker_ip, 1883, 60)
        client.subscribe("telemetry/industrial_pico")

        self.stdout.write(self.style.SUCCESS("MQTT-to-Channels Real-Time Bridge Active..."))
        client.loop_forever()
