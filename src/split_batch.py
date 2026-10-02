"""Reads an S3 batch and returns its individual, non-empty log lines."""
from datetime import timezone

import boto3


S3 = boto3.client("s3")


def handler(event, _context):
    bucket = event["bucket"]
    key = event["key"]
    object_data = S3.get_object(Bucket=bucket, Key=key)
    text = object_data["Body"].read().decode("utf-8", errors="replace")
    # The S3 object timestamp, rather than the timestamp embedded in the log line.
    last_modified = object_data["LastModified"].astimezone(timezone.utc).isoformat()
    return {
        "bucket": bucket,
        "key": key,
        "last_modified": last_modified,
        "lines": [line for line in text.splitlines() if line.strip()],
    }
