# Rideau Canal Sensor Simulation

This Python simulator uses the Azure IoT Device SDK to send one JSON telemetry message from each of three registered IoT devices approximately every ten seconds. Each location has a different simulated baseline and small random variation. No real measurements are used.

## Prerequisites and setup

Python 3.9+, Azure IoT Hub, three registered device identities, and their device connection strings. Install dependencies in a virtual environment:

```bash
python -m venv .venv
# Bash: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set `DOWS_LAKE`, `FIFTH_AVENUE`, `NAC` to the matching device connection strings. Do not commit `.env`. The main repository configuration script can generate it securely in Azure Cloud Shell.

```bash
python sensor_simulator.py --minutes 30
```

## Code structure

- `SENSORS`: names and baseline measurements for the three locations.
- `reading(profile)`: creates the timestamp and randomized measurements.
- `main()`: connects each registered client, sends telemetry, paces the loop and closes connections on exit.

## Example sensor data (illustrative)

```json
{"location":"Dow's Lake","timestamp":"2026-12-11T20:00:00.000Z","iceThickness":34.2,"surfaceTemperature":-4.8,"snowAccumulation":1.7,"externalTemperature":-8.1}
```

`location` is a string; `timestamp` is an ISO 8601 UTC timestamp; ice thickness and snow accumulation are numbers in cm; surface and external temperatures are numbers in °C. Each message uses JSON content type and UTF-8 encoding.

## Troubleshooting

- Missing environment variable: verify `.env` is in this folder and variable names match.
- Unauthorized: verify the device connection string matches its registered device identity; never share it.
- No incoming events: check IoT Hub metrics and ensure the device is enabled. Verify internet access and the IoT Hub quota.
- No aggregated output: verify the Stream Analytics job is running and allow a five-minute window to close.

## Test results

On December 11, 2026, the completed 30-minute test sent 540 messages, corresponding to 180 readings per device. IoT Hub telemetry, Stream Analytics output, Cosmos DB documents and Blob Storage archives were verified in the Azure portal. See the [main repository](https://github.com/SamVachon/CST8916-Final-Project) for screenshots and analysis.

## AI assistance

ChatGPT drafted the initial code and setup instructions. I ran the simulator, verified the actual Azure pipeline and captured the test evidence. See the main project README for the full disclosure.
