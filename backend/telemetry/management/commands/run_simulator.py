import json
import math
import os
import random
import time
import paho.mqtt.client as mqtt
from django.core.management.base import BaseCommand
from devices.models import DeviceConfig
from telemetry.models import TestRun

MQTT_TOPIC = "telemetry/industrial_pico"
CONTROL_TOPIC = "telemetry/control"
PHASES = ["IDLE", "NOMINAL_LOAD", "HIGH_LOAD"]

class Command(BaseCommand):
    help = "Simulates Pico W SunFounder sensors based on active DeviceConfig and TestRun scenario"

    def handle(self, *args, **options):
        broker_host = os.getenv("MQTT_BROKER_HOST", "mqtt-broker")
        broker_port = int(os.getenv("MQTT_PORT", 1883))

        # Load initial state from Postgres so restarts resume seamlessly
        config, _ = DeviceConfig.objects.get_or_create(pk=1)
        active_run = TestRun.objects.filter(is_active=True).first()

        state = {
            "source_mode": config.source_mode,
            "sample_rate": config.sample_rate,
            "scenario": active_run.scenario if active_run else "normal",
            "ramp": 0,
        }

        def on_control_message(client, userdata, msg):
            try:
                data = json.loads(msg.payload.decode("utf-8"))
                if "source_mode" in data:
                    state["source_mode"] = data["source_mode"]
                if "sample_rate" in data:
                    state["sample_rate"] = float(data["sample_rate"])
                if "scenario" in data and data["scenario"] != state["scenario"]:
                    state["scenario"] = data["scenario"]
                    state["ramp"] = 0  # Reset ramp when switching scenarios
                self.stdout.write(f"🔄 Simulator updated state: {state}")
            except Exception as e:
                self.stderr.write(f"Failed to parse control message: {e}")

        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        client.on_message = on_control_message
        client.connect(broker_host, broker_port, 60)
        client.subscribe(CONTROL_TOPIC)
        client.loop_start()

        self.stdout.write(self.style.SUCCESS(f"🧪 Pico W Simulator linked to {broker_host}:{broker_port}"))

        tick = 0
        try:
            while True:
                # Pause publishing whenever user switches UI to Real Hardware mode
                if state["source_mode"] != "SIMULATOR":
                    time.sleep(1.0)
                    continue

                scenario = state["scenario"]

                # Default phase matches the active scenario instead of blindly cycling
                if scenario == "thermal_runaway":
                    state["ramp"] += 1
                    base_temp = min(95.0, 25.0 + state["ramp"] * 1.1)
                    phase = "CRITICAL_OVERHEAT" if base_temp > config.temp_max else "HIGH_LOAD"
                elif scenario == "high_frequency":
                    base_temp = 24.0 + 2.5 * math.sin(tick * 0.1)
                    phase = "HIGH_LOAD"
                elif scenario == "sensor_drift":
                    base_temp = 24.0 + 2.5 * math.sin(tick * 0.1) + 5.0
                    phase = "NOMINAL_LOAD"
                else:
                    base_temp = 24.0 + 2.5 * math.sin(tick * 0.1)
                    phase = "NOMINAL_LOAD"

                temperature = round(base_temp + random.uniform(-0.2, 0.2), 2)

                # 2. Motor RPM (0 - 4000 RPM) - Potentiometer Dial
                if scenario == "high_frequency":
                    base_rpm = 2200.0 + 1400.0 * math.sin(tick * 1.3)
                    phase = "HIGH_LOAD"
                else:
                    base_rpm = 800.0 if phase == "IDLE" else 2200.0 + 700.0 * math.sin(tick * 0.08)
                motor_rpm = round(max(0.0, min(4000.0, base_rpm + random.uniform(-15.0, 15.0))), 1)

                # 3. Relative Humidity (%) - DHT11 (inversely related to temp)
                base_humidity = 58.0 - (temperature - 24.0) * 0.7
                humidity = round(max(15.0, min(95.0, base_humidity + random.uniform(-0.5, 0.5))), 1)

                # 4. Ambient Light (%) - Photoresistor (periodic shadow dip every 20 ticks)
                base_light = 22.0 if (tick % 20) in (0, 1, 2) else 68.0 + 5.0 * math.cos(tick * 0.05)
                ambient_light = round(max(0.0, min(100.0, base_light + random.uniform(-1.0, 1.0))), 1)

                payload = {
                    "transport": "SIMULATOR",
                    "temperature_c": temperature,
                    "motor_rpm": motor_rpm,
                    "humidity_pct": humidity,
                    "ambient_light_pct": ambient_light,
                    "phase_string": phase,
                    "sequence_id": int(time.time()),
                }

                client.publish(MQTT_TOPIC, json.dumps(payload))
                self.stdout.write(f"📡 [{scenario}] Published: {payload}")

                tick += 1
                time.sleep(max(0.2, state["sample_rate"]))

        except KeyboardInterrupt:
            self.stdout.write("\nStopping Simulator...")
        finally:
            client.loop_stop()
            client.disconnect()
