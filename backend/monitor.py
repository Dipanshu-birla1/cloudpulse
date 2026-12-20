import os
import time
import urllib.request
from datetime import datetime, timezone
import boto3
from aws_lambda_powertools import Logger, Metrics
from aws_lambda_powertools.metrics import MetricUnit

logger = Logger(service="cloudpulse-monitor")
metrics = Metrics(namespace="CloudPulse", service="monitor")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ.get("TABLE_NAME", "CloudPulseMonitors"))

def ping_url(url: str, timeout: int = 5) -> dict:
    start = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CloudPulse-Monitor/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return {"status": "UP", "code": resp.status, "latency_ms": latency_ms}
    except Exception as e:
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return {"status": "DOWN", "code": 0, "latency_ms": latency_ms, "error": str(e)}

@logger.inject_lambda_context
@metrics.log_metrics
def lambda_handler(event, context):
    """Triggered every 5 minutes by Amazon EventBridge to check all registered endpoints."""
    items = table.scan().get("Items", [])
    results = []

    for item in items:
        res = ping_url(item["url"])
        now = datetime.now(timezone.utc).isoformat()
        table.update_item(
            Key={"id": item["id"]},
            UpdateExpression="SET #s = :s, status_code = :c, latency_ms = :l, last_checked = :t",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":s": res["status"],
                ":c": res["code"],
                ":l": str(res["latency_ms"]),
                ":t": now,
            },
        )
        metrics.add_metric(name="EndpointLatency", unit=MetricUnit.Milliseconds, value=res["latency_ms"])
        logger.info({"endpoint": item["url"], **res})
        results.append({"id": item["id"], **res})

    return {"checked": len(results), "results": results}
