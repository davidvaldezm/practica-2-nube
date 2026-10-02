"""Starts one Step Functions execution for every uploaded S3 log batch."""
import json
import os
import urllib.parse

import boto3


SFN = boto3.client("stepfunctions")
STATE_MACHINE_ARN = os.environ["STATE_MACHINE_ARN"]


def handler(event, _context):
    """Translate S3 notifications into the small input contract of the state machine."""
    started = []
    for record in event.get("Records", []):
        s3 = record["s3"]
        bucket = s3["bucket"]["name"]
        key = urllib.parse.unquote_plus(s3["object"]["key"])
        if not key.startswith("batches/") or not key.endswith(".log"):
            continue
        response = SFN.start_execution(
            stateMachineArn=STATE_MACHINE_ARN,
            input=json.dumps({"bucket": bucket, "key": key}),
        )
        started.append(response["executionArn"])
    return {"started": started}
