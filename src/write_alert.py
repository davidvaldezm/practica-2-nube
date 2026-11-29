"""Persists suspicious lines in the separate SecurityAlerts table."""
import os

import boto3
from persistence import put_item


TABLE = boto3.resource("dynamodb").Table(os.environ["ALERTS_TABLE"])


def handler(event, _context):
    item = {
        "id": event["id"],
        "timestamp": event["timestamp"],
        "host": event["host"],
        "log": event["log"],
        "severity": event["severity"],
        "LastModified": event["last_modified"],
    }
    put_item(TABLE, item)
    return {"id": item["id"], "stored": "SecurityAlerts"}
