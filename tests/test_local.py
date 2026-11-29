"""Dependency-free local checks for the Práctica 2 Lambda contracts."""
import importlib
import json
import os
import sys
import types
import unittest
from unittest.mock import Mock
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("LOGS_TABLE", "Logs")
os.environ.setdefault("ALERTS_TABLE", "SecurityAlerts")
os.environ.setdefault("STATE_MACHINE_ARN", "arn:aws:states:us-east-1:123456789012:stateMachine:test")


class FakeTable:
    def __init__(self):
        self.items = []
        self.query_args = None
        self.scan_calls = 0

    def put_item(self, Item):
        self.items.append(Item)

    def query(self, **kwargs):
        self.query_args = kwargs
        ordered = sorted(self.items, key=lambda item: item["LastModified"], reverse=True)
        return {"Items": ordered[: kwargs["Limit"]]}

    def scan(self, **_kwargs):
        self.scan_calls += 1
        return {"Items": list(self.items)}


class FakeDynamoResource:
    def __init__(self, logs, alerts):
        self.tables = {"Logs": logs, "SecurityAlerts": alerts}

    def Table(self, name):
        return self.tables[name]


class FakeKey:
    def __init__(self, name):
        self.name = name

    def eq(self, value):
        return (self.name, value)


LOGS = FakeTable()
ALERTS = FakeTable()
fake_boto3 = types.ModuleType("boto3")
fake_boto3.resource = lambda _service: FakeDynamoResource(LOGS, ALERTS)
fake_boto3.client = lambda _service: None
fake_conditions = types.ModuleType("boto3.dynamodb.conditions")
fake_conditions.Key = FakeKey
sys.modules["boto3"] = fake_boto3
sys.modules["boto3.dynamodb"] = types.ModuleType("boto3.dynamodb")
sys.modules["boto3.dynamodb.conditions"] = fake_conditions

classify = importlib.import_module("classify")
write_log = importlib.import_module("write_log")
write_alert = importlib.import_module("write_alert")
get_logs = importlib.import_module("get_logs")
get_alerts = importlib.import_module("get_alerts")
split_batch = importlib.import_module("split_batch")
starter = importlib.import_module("starter")
persistence = importlib.import_module("persistence")


def event(line, last_modified="2026-10-01T12:00:00+00:00"):
    return classify.handler({"line": line, "last_modified": last_modified}, None)


class LambdaContractTests(unittest.TestCase):
    def test_logs_query_continues_until_top_across_pages(self):
        original = get_logs.TABLE
        table = Mock()
        table.query.side_effect = [
            {"Items": [{"id": "newest"}], "LastEvaluatedKey": {"id": "newest"}},
            {"Items": [{"id": "older"}]},
        ]
        get_logs.TABLE = table
        try:
            response = get_logs.handler({"queryStringParameters": {"top": "2"}}, None)
            self.assertEqual([item["id"] for item in json.loads(response["body"])], ["newest", "older"])
            self.assertEqual(table.query.call_args_list[1].kwargs["Limit"], 1)
            self.assertEqual(table.query.call_args_list[1].kwargs["ExclusiveStartKey"], {"id": "newest"})
        finally:
            get_logs.TABLE = original

    def test_throttling_exposes_the_workflow_retry_error(self):
        error = Exception("capacity exceeded")
        error.response = {"Error": {"Code": "ProvisionedThroughputExceededException"}}
        table = Mock()
        table.put_item.side_effect = error
        with self.assertRaises(persistence.DynamoDBThrottlingError):
            persistence.put_item(table, {"id": "test"})

    def test_non_throttling_errors_are_not_hidden(self):
        error = Exception("access denied")
        error.response = {"Error": {"Code": "AccessDeniedException"}}
        table = Mock()
        table.put_item.side_effect = error
        with self.assertRaises(Exception) as caught:
            persistence.put_item(table, {"id": "test"})
        self.assertIs(caught.exception, error)

    def test_classification_and_routing_payloads(self):
        normal = event("Jun 15 10:00:01 web-01 sshd[1]: Accepted publickey for deploy")
        alert = event("Jun 15 10:00:18 web-01 sshd[2]: Invalid user admin from 198.51.100.42")
        self.assertFalse(normal["is_suspicious"])
        self.assertEqual(normal["severity"], "INFO")
        self.assertTrue(alert["is_suspicious"])
        self.assertEqual(alert["host"], "web-01")
        self.assertEqual(alert["severity"], "HIGH")

    def test_writes_and_required_api_responses(self):
        LOGS.items.clear()
        ALERTS.items.clear()
        normal = event("Jun 15 10:00:01 web-01 sshd[1]: Accepted publickey for deploy")
        alert = event("Jun 15 10:00:18 web-01 sshd[2]: POSSIBLE BREAK-IN ATTEMPT! from 198.51.100.42")
        write_log.handler(normal, None)
        write_alert.handler(alert, None)

        logs_response = get_logs.handler({"queryStringParameters": {"top": "1"}}, None)
        self.assertEqual(logs_response["statusCode"], 200)
        self.assertEqual(LOGS.query_args["IndexName"], "RecentLogsByLastModified")
        self.assertFalse(LOGS.query_args["ScanIndexForward"])
        self.assertEqual(LOGS.query_args["Limit"], 1)

        alerts_response = get_alerts.handler({}, None)
        alerts = json.loads(alerts_response["body"])
        self.assertEqual(alerts_response["statusCode"], 200)
        self.assertEqual(len(alerts), 1)
        self.assertTrue({"id", "timestamp", "host", "log", "severity"}.issubset(alerts[0]))

    def test_split_batch_uses_s3_last_modified(self):
        class Body:
            def read(self):
                return b"one\n\n two\n"

        class S3:
            def get_object(self, **_kwargs):
                return {"Body": Body(), "LastModified": datetime(2026, 10, 1, tzinfo=timezone.utc)}

        split_batch.S3 = S3()
        result = split_batch.handler({"bucket": "bucket", "key": "batches/one.log"}, None)
        self.assertEqual(result["lines"], ["one", " two"])
        self.assertEqual(result["last_modified"], "2026-10-01T00:00:00+00:00")

    def test_s3_notification_starts_one_execution(self):
        started = []

        class StateFunctions:
            def start_execution(self, **kwargs):
                started.append(kwargs)
                return {"executionArn": "arn:aws:states:example"}

        starter.SFN = StateFunctions()
        result = starter.handler(
            {"Records": [{"s3": {"bucket": {"name": "bucket"}, "object": {"key": "batches%2Fone.log"}}}]},
            None,
        )
        self.assertEqual(result["started"], ["arn:aws:states:example"])
        self.assertEqual(json.loads(started[0]["input"]), {"bucket": "bucket", "key": "batches/one.log"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
