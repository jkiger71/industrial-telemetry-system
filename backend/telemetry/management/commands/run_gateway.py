import json
import os
import time
import paho.mqtt.client as mqtt
import serial
from django.core.management.base import BaseCommand
from devices.models import DeviceConfig

MQTT_TOPIC = "telemetry/industrial_pico"
CONTROL_TOPIC = "telemetry/control"
WIFI_TOPIC = "telemetry/wifi_provision"


class Command(BaseCommand):
    help = "Bridges USB Serial telemetry from Pico W to Mosquitto MQTT and handles Wi-Fi provisioning"

    def handle(self, *args, **options):
        serial_port = os.getenv("SERIAL_PORT", "/dev/ttyACM0")
        baud_rate = int(os.getenv("BAUD_RATE", 115200))
        broker_host = os.getenv("MQTT_BROKER_HOST", "mqtt-broker")
        broker_port = int(os.getenv("MQTT_PORT", 1883))

        config, _ = DeviceConfig.objects.get_or_create(pk=1)
        state = {
            "source_mode": config.source_mode,
            "pending_wifi": None,
        }

        def on_mqtt_message(client, userdata, msg):
            try:
                data = json.loads(msg.payload.decode("utf-8"))
                if msg.topic == CONTROL_TOPIC and "source_mode" in data:
                    state["source_mode"] = data["source_mode"]
                    self.stdout.write(f"Gateway source_mode updated: {state['source_mode']}")
                elif msg.topic == WIFI_TOPIC:
                    state["pending_wifi"] = data
                    self.stdout.write("Queued Wi-Fi credentials for live Pico W handshake...")
            except Exception as e:
                self.stderr.write(f"Failed to parse MQTT message on {msg.topic}: {e}")

        mqtt_client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        mqtt_client.on_message = on_mqtt_message
        mqtt_client.connect(broker_host, broker_port, 60)
        mqtt_client.subscribe([(CONTROL_TOPIC, 0), (WIFI_TOPIC, 0)])
        mqtt_client.loop_start()

        self.stdout.write(self.style.SUCCESS(f"Pico USB Gateway linked to {broker_host}:{broker_port}"))

        try:
            while True:
                try:
                    with serial.Serial(serial_port, baud_rate, timeout=0.5) as ser:
                        self.stdout.write(self.style.SUCCESS(f"Connected to Pico W on {serial_port}"))

                        while True:
                            # 1. Handle Wi-Fi provisioning if queued from Vue Settings
                            if state["pending_wifi"] is not None:
                                creds = state["pending_wifi"]
                                state["pending_wifi"] = None
                                self._provision_wifi(ser, creds)

                            # 2. Read incoming serial lines
                            if ser.in_waiting > 0:
                                line = ser.readline().decode("utf-8", errors="ignore").strip()

                                # Skip forwarding telemetry if UI is currently in Simulator mode
                                if state["source_mode"] != "HARDWARE":
                                    continue

                                if line.startswith("DATA:"):
                                    parts = line.replace("DATA:", "").split(",")
                                    if len(parts) >= 4:
                                        payload = {
                                            "transport": "USB",
                                            "temperature_c": float(parts[0]),
                                            "motor_rpm": float(parts[1]),
                                            "humidity_pct": float(parts[2]),
                                            "ambient_light_pct": float(parts[3]),
                                            "phase_string": parts[4] if len(parts) >= 5 else "NOMINAL_LOAD",
                                            "sequence_id": int(time.time()),
                                        }
                                        mqtt_client.publish(MQTT_TOPIC, json.dumps(payload))
                            else:
                                time.sleep(0.05)

                except serial.SerialException:
                    # Board unplugged or not attached yet—wait quietly and retry
                    time.sleep(3.0)

        except KeyboardInterrupt:
            self.stdout.write("\nStopping USB Gateway...")
        finally:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()

    def _provision_wifi(self, ser, creds):
        """Verifies Pico W is responsive via PING/PONG before sending Wi-Fi credentials."""
        ser.reset_input_buffer()
        ser.write(b"PING\n")

        deadline = time.time() + 2.0
        alive = False
        while time.time() < deadline:
            if ser.in_waiting > 0:
                reply = ser.readline().decode("utf-8", errors="ignore").strip()
                if reply == "PONG":
                    alive = True
                    break
            time.sleep(0.05)

        if not alive:
            self.stderr.write("Pico W did not respond to PING; aborted Wi-Fi provisioning.")
            return

        wifi_msg = f"WIFI:{json.dumps(creds)}\n".encode("utf-8")
        ser.write(wifi_msg)
        self.stdout.write(self.style.SUCCESS("PONG received—Wi-Fi credentials sent to Pico W."))
