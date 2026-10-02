"""Persists suspicious lines in the separate SecurityAlerts table."""
import os

import boto3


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
    TABLE.put_item(Item=item)
    return {"id": item["id"], "stored": "SecurityAlerts"}
