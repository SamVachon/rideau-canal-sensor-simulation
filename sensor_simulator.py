"""Send simulated telemetry from three registered IoT Hub devices."""
import argparse
import json
import os
import random
import time
from datetime import datetime, timezone
from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

# Different baselines demonstrate all three safety categories.
SENSORS = {
    "DOWS_LAKE": ("Dow's Lake", 34, -5, 1.8, -8),
    "FIFTH_AVENUE": ("Fifth Avenue", 28, -1, 3.0, -4),
    "NAC": ("NAC", 22, 1, 4.5, -1),
}


def reading(profile):
    location, ice, surface, snow, outside = profile
    return {
        "location": location,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "iceThickness": round(ice + random.uniform(-1.5, 1.5), 2),
        "surfaceTemperature": round(surface + random.uniform(-0.8, 0.8), 2),
        "snowAccumulation": round(max(0, snow + random.uniform(-0.5, 0.5)), 2),
        "externalTemperature": round(outside + random.uniform(-1.0, 1.0), 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=float, default=30)
    args = parser.parse_args()
    if args.minutes <= 0:
        parser.error("--minutes must be positive")
    load_dotenv()
    clients = {}
    try:
        for name in SENSORS:
            connection = os.getenv(name)
            if not connection:
                raise RuntimeError(f"Missing environment variable {name}")
            clients[name] = IoTHubDeviceClient.create_from_connection_string(connection)
            clients[name].connect()
        deadline = time.monotonic() + args.minutes * 60
        sent = 0
        while time.monotonic() < deadline:
            tick = time.monotonic()
            for name, profile in SENSORS.items():
                data = reading(profile)
                message = Message(json.dumps(data))
                message.content_type = "application/json"
                message.content_encoding = "utf-8"
                clients[name].send_message(message)
                sent += 1
                print(f"Sent #{sent}: {json.dumps(data)}", flush=True)
            time.sleep(max(0, min(10 - (time.monotonic() - tick), deadline - time.monotonic())))
    except KeyboardInterrupt:
        print("Simulation stopped by user.")
    finally:
        for client in clients.values():
            client.shutdown()


if __name__ == "__main__":
    main()
