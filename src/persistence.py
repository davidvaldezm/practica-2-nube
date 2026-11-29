"""Expose a stable Lambda error name for Step Functions throttling retries."""


class DynamoDBThrottlingError(Exception):
    """A transient DynamoDB capacity error that the workflow may retry."""


def put_item(table, item):
    try:
        table.put_item(Item=item)
    except Exception as error:
        code = getattr(error, "response", {}).get("Error", {}).get("Code")
        if code in {"ProvisionedThroughputExceededException", "ThrottlingException", "RequestLimitExceeded"}:
            raise DynamoDBThrottlingError(code) from error
        raise
