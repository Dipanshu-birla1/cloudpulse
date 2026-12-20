import os
import json
import uuid
from datetime import datetime, timezone
import boto3
from aws_lambda_powertools import Logger
from cloudpulse.backend.monitor import ping_url

logger = Logger(service="cloudpulse-api")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ.get("TABLE_NAME", "CloudPulseMonitors"))

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json",
}

@logger.inject_lambda_context
def lambda_handler(event, context):
    method = event.get("httpMethod", "")
    path_params = event.get("pathParameters") or {}

    if method == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    if method == "GET":
        items = table.scan().get("Items", [])
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": json.dumps(items)}

    if method == "POST":
        body = json.loads(event.get("body") or "{}")
        url = body.get("url", "").strip()
        name = body.get("name", url).strip()
        if not url.startswith(("http://", "https://")):
            return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": "Valid http/https URL required"})}

        check = ping_url(url)
        item = {
            "id": str(uuid.uuid4())[:8],
            "name": name,
            "url": url,
            "status": check["status"],
            "status_code": check["code"],
            "latency_ms": str(check["latency_ms"]),
            "last_checked": datetime.now(timezone.utc).isoformat(),
        }
        table.put_item(Item=item)
        logger.info(f"Added monitor {name} ({url})")
        return {"statusCode": 201, "headers": CORS_HEADERS, "body": json.dumps(item)}

    if method == "DELETE" and "id" in path_params:
        table.delete_item(Key={"id": path_params["id"]})
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": json.dumps({"deleted": path_params["id"]})}

    return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": "Unsupported route"})}
