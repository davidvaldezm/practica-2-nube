"""HTTP API handler for GET /alerts."""
import json
import os
from decimal import Decimal

import boto3


TABLE = boto3.resource("dynamodb").Table(os.environ["ALERTS_TABLE"])


def _json_default(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Unsupported value: {type(value)!r}")


def handler(_event, _context):
    items = []
    response = TABLE.scan()
    items.extend(response.get("Items", []))
    while "LastEvaluatedKey" in response:
        response = TABLE.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))
    items.sort(key=lambda item: item.get("LastModified", ""), reverse=True)
    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(items, default=_json_default),
    }
