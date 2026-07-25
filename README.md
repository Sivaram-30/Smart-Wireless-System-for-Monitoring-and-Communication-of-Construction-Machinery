# Smart Wireless System for Monitoring and Communication of Construction Machinery

An end-to-end IoT system that monitors real-time health metrics of construction machinery — vibration, temperature, humidity, fuel, and GPS location — using ESP32 microcontrollers and wireless sensors, streamed to AWS for cloud-based predictive maintenance.

## Overview

Unplanned equipment downtime is a major cost driver in construction operations. This project addresses that by continuously streaming sensor data from machinery to the cloud, applying a rule-based fault prediction model to flag anomalies in real time, and surfacing alerts through a live dashboard with historical trend analysis.

## Architecture

![Project Architecture](Project_Architecture.png)

**Data flow:** ESP32 + sensors → MQTT → AWS Lambda (`Iotprocessor.py`) → DynamoDB → AWS Lambda (`apilambdaHandler.py`) → Dashboard

![AWS Workflow](AWS_Workflow.png)
![Sequential Workflow Diagram](Sequential_Workflow_Diagram.png)

## Features

- **Real-time sensor monitoring** — engine temperature, vibration, humidity, and fuel level from machinery
- **Wireless data ingestion** — ESP32 microcontrollers stream telemetry via MQTT/HTTP to a Lambda endpoint
- **Rule-based fault prediction** — per-machine threshold model classifies each reading as Normal, Warning, or Fault, with a weighted confidence score and human-readable reason (e.g. "Critical temperature", "Low fuel")
- **Serverless storage** — telemetry and predictions persisted to DynamoDB (`MachineryData` table), keyed by machine ID and timestamp
- **Live data API** — a second Lambda queries DynamoDB for the latest reading per machine to power the dashboard
- **GPS tracking** — location coordinates logged alongside sensor data
- **Live dashboard** — analytics and historical trend visualization
- **Secure access** — login-protected web interface

## Screenshots

| Login Page | Analytics Dashboard |
|---|---|
| ![Login](Login_Page.png) | ![Dashboard](Analystics_Dashboard.png) |

| GPS Tracking | AI Fault Prediction |
|---|---|
| ![GPS](GPS_Location_Tracking.png) | ![AI Prediction](AI_FAULT_Prediction.png) |

![Hardware Setup](Hardware_Setup.png)

## Tech Stack

- **Hardware:** ESP32 microcontrollers, vibration/temperature/humidity/fuel/GPS sensors
- **Cloud:** AWS Lambda, DynamoDB, MQTT
- **Backend:** Python (boto3)
- **Frontend:** HTML dashboard

## Project Structure                                                                                                         
\`\`\`
├── Iotprocessor.py           # Ingest Lambda — receives sensor telemetry, runs
│                              # threshold-based fault prediction, writes to DynamoDB
├── apilambdaHandler.py       # Query Lambda — fetches the latest reading per
│                              # machine from DynamoDB for the dashboard
├── website_program.html      # Dashboard web interface
├── Project_Presentation.ppt  # Project presentation slides
└── *.png                     # Architecture diagrams & screenshots
\`\`\`
## How It Works

1. **Ingestion (`Iotprocessor.py`):** Receives telemetry (engine temp, vibration, humidity, fuel, GPS) from the ESP32 device via an API event, computes a fault prediction against per-machine thresholds, and stores the full record — including the prediction, confidence score, and reason — in DynamoDB.
2. **Fault Prediction Logic:** Each metric is checked against warning and critical thresholds (currently tuned for `Excavator_01`). Breaching a threshold contributes a weighted score toward an overall Warning/Fault classification, with all triggered reasons reported together.
3. **Retrieval (`apilambdaHandler.py`):** Queries DynamoDB for the most recent record for a given machine (sorted by timestamp, limited to 1) and returns it as JSON for the dashboard to render.

## Impact

Reduces unplanned equipment downtime by detecting anomalies early using live sensor thresholds, enabling proactive maintenance scheduling backed by historical trend data.

## Author

**Sivaram P** — [GitHub](https://github.com/Sivaram-30)
