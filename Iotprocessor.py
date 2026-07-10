import json
import boto3
import datetime
from decimal import Decimal

# ================= AWS =================
dynamodb = boto3.resource('dynamodb')
TABLE_NAME = 'MachineryData'

# ================= TABLE =================
table = dynamodb.Table(TABLE_NAME)

# =====================================================
# Convert float → Decimal (Required for DynamoDB)
# =====================================================
def to_decimal(value):
    try:
        return Decimal(str(value))
    except:
        return Decimal("0")


# =====================================================
# FAULT PREDICTION (UNCHANGED THRESHOLDS)
# =====================================================
def predict_fault_phase1(engine_temp, vibration, humidity, fuel, machine_id):

    thresholds = {
        'Excavator_01': {
            'temp_critical': 40,
            'temp_warning': 35,
            'vibration_critical': 12,
            'vibration_warning': 9,
            'humidity_critical': 80,
            'humidity_warning': 70,
            'fuel_critical': 25,
            'fuel_warning': 35
        }
    }

    t = thresholds.get(machine_id, thresholds['Excavator_01'])

    prediction = "Normal"
    fault_score = 0.0
    reasons = []

    # Temperature
    if engine_temp >= t['temp_critical']:
        prediction = "Fault"
        fault_score += 0.4
        reasons.append("Critical temperature")
    elif engine_temp >= t['temp_warning']:
        prediction = "Warning"
        fault_score += 0.2
        reasons.append("High temperature")

    # Vibration
    if vibration >= t['vibration_critical']:
        prediction = "Fault"
        fault_score += 0.3
        reasons.append("High vibration")
    elif vibration >= t['vibration_warning']:
        prediction = "Warning"
        fault_score += 0.15
        reasons.append("Moderate vibration")

    # Humidity
    if humidity <= t['humidity_critical']:
        prediction = "Fault"
        fault_score += 0.3
        reasons.append("High humidity")

    # Fuel
    if fuel <= t['fuel_critical']:
        prediction = "Fault"
        fault_score += 0.2
        reasons.append("Low fuel")

    if not reasons:
        reasons.append("All sensors normal")

    return prediction, min(fault_score, 1.0), "; ".join(reasons)


# =====================================================
# MAIN LAMBDA HANDLER
# =====================================================
def lambda_handler(event, context):

    try:
        print("Incoming Event:", event)

        # -------- Parse body --------
        if "body" in event:
            body = json.loads(event["body"])
        else:
            body = event

        machine_id = body.get("machine_id", "Unknown")

        # Accept BOTH old & new field names
        engine_temp = float(body.get("engine_temp",
                           body.get("temperature", 0)))

        humidity = float(body.get("humidity", 0))
        vibration = float(body.get("vibration", 0))
        fuel = float(body.get("fuel", 0))

        lat = str(body.get("lat", "0"))
        lng = str(body.get("lng", "0"))

        timestamp = datetime.datetime.utcnow().isoformat()

        # -------- Prediction --------
        predicted_issue, confidence, reason = predict_fault_phase1(
            engine_temp,
            vibration,
            humidity,
            fuel,
            machine_id
        )

        # -------- DynamoDB Item --------
        item = {
            "machine_id": machine_id,
            "timestamp": timestamp,

            "engine_temp": to_decimal(engine_temp),
            "humidity": to_decimal(humidity),
            "vibration": to_decimal(vibration),
            "fuel": to_decimal(fuel),

            "lat": lat,
            "lng": lng,

            "predicted_issue": predicted_issue,
            "confidence_score": to_decimal(confidence),
            "fault_reason": reason,

            # IMPORTANT → marks LIVE DEVICE DATA
            "phase": "live_device"
        }

        table.put_item(Item=item)

        print("Saved to DynamoDB:", item)

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
            },
            "body": json.dumps({
                "message": "Telemetry stored",
                "machine_id": machine_id,
                "prediction": predicted_issue
            })
        }

    except Exception as e:

        print("Lambda ERROR:", str(e))

        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "error": str(e)
            })
        }
