"""HTTP API handler for GET /logs?top=N, using the ordered GSI rather than Scan."""
import json
import os
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key


TABLE = boto3.resource("dynamodb").Table(os.environ["LOGS_TABLE"])


def _json_default(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Unsupported value: {type(value)!r}")


def handler(event, _context):
    raw_top = (event.get("queryStringParameters") or {}).get("top", "10")
    try:
        top = int(raw_top)
    except (TypeError, ValueError):
        top = 10
    top = min(max(top, 1), 1000)
    items = []
    query = {
        "IndexName": "RecentLogsByLastModified",
        "KeyConditionExpression": Key("GSI1PK").eq("LOG"),
        "Limit": top,
        "ScanIndexForward": False,
    }
    while len(items) < top:
        query["Limit"] = top - len(items)
        response = TABLE.query(**query)
        items.extend(response.get("Items", []))
        if "LastEvaluatedKey" not in response:
            break
        query["ExclusiveStartKey"] = response["LastEvaluatedKey"]
    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(items, default=_json_default),
    }
