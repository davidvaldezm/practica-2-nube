"""Persists normal lines with the static-key, time-sorted GSI attributes."""
import os

import boto3


TABLE = boto3.resource("dynamodb").Table(os.environ["LOGS_TABLE"])


def handler(event, _context):
    item = {
        "id": event["id"],
        "timestamp": event["timestamp"],
        "host": event["host"],
        "log": event["log"],
        "severity": event["severity"],
        "GSI1PK": "LOG",
        "LastModified": event["last_modified"],
    }
    TABLE.put_item(Item=item)
    return {"id": item["id"], "stored": "Logs"}
