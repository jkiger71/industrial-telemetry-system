import os
import json
import time
import math
import random
import paho.mqtt.client as mqtt

MQTT_BROKER = os.getenv('MQTT_HOST', 'mqtt-broker')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))
MQTT_TOPIC = 'telemetry/industrial_pico'

PHASES = ["IDLE", "SPINUP", "NOMINAL_LOAD", "HIGH_LOAD", "COOLDOWN"]

print("🧪 Initializing Industrial Pico Simulator...")

mqtt_client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()
print(f"✅ Simulator connected to {MQTT_BROKER}:{MQTT_PORT}")

tick = 0
try:
    while True:
        # Cycle through operational phases every 15 readings
        phase = PHASES[(tick // 15) % len(PHASES)]

        # Generate smooth, realistic sensor curves + minor noise
        base_temp = 68.0 + 14.0 * math.sin(tick * 0.12)
        oil_temp = round(base_temp + random.uniform(-0.8, 0.8), 2)

        base_rpm = 1450.0 if phase == "IDLE" else 3200.0 + 300.0 * math.cos(tick * 0.15)
        motor_rpm = round(base_rpm + random.uniform(-15.0, 15.0), 1)

        # Viscosity naturally drops slightly as oil temperature rises
        viscosity = round(max(12.0, 65.0 - (oil_temp * 0.55) + random.uniform(-0.5, 0.5)), 2)

        payload = {
            "oil_temperature_c": oil_temp,
            "motor_rpm": motor_rpm,
            "fluid_viscosity_cst": viscosity,
            "phase_string": phase,
            "sequence_id": int(time.time()),
            "anomaly_flag": 1 if oil_temp > 80.0 else 0
        }

        mqtt_client.publish(MQTT_TOPIC, json.dumps(payload))
        print(f"📡 Simulated MQTT Packet: {payload}")

        tick += 1
        time.sleep(1.5)

except KeyboardInterrupt:
    print("\nStopping Simulator...")
finally:
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
