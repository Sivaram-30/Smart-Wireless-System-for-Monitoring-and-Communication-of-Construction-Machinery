import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key

# ================= AWS =================
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('MachineryData')

# ================= CORS =================
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "*",
    "Access-Control-Allow-Methods": "GET,OPTIONS"
}

# ================= Decimal Fix =================
def convert_decimal(obj):
    if isinstance(obj, list):
        return [convert_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: convert_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return float(obj)
    else:
        return obj


# =====================================================
# MAIN HANDLER
# =====================================================
def lambda_handler(event, context):

    try:
        machine_id = "Excavator_01"

        # ---- QUERY ONLY LATEST RECORD ----
        response = table.query(
            KeyConditionExpression=Key("machine_id").eq(machine_id),
            ScanIndexForward=False,   # newest first
            Limit=1                   # ⭐ MOST IMPORTANT FIX
        )

        items = response.get("Items", [])

        items = convert_decimal(items)

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps(items)
        }

    except Exception as e:

        print("ERROR:", str(e))

        return {
            "statusCode": 500,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": str(e)})
        }
