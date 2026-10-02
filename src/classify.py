"""Classifies OpenSSH log lines and extracts the fields shown by the API."""
import re
import uuid
from datetime import datetime, timezone


SUSPICIOUS_MARKERS = ("Invalid user", "POSSIBLE BREAK-IN ATTEMPT")
SYSLOG = re.compile(r"^(?P<timestamp>[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)")


def handler(event, _context):
    line = event["line"]
    match = SYSLOG.match(line)
    is_suspicious = any(marker in line for marker in SUSPICIOUS_MARKERS)
    return {
        "id": str(uuid.uuid4()),
        "timestamp": match.group("timestamp") if match else datetime.now(timezone.utc).isoformat(),
        "host": match.group("host") if match else "unknown",
        "log": line,
        "severity": "HIGH" if is_suspicious else "INFO",
        "is_suspicious": is_suspicious,
        "last_modified": event["last_modified"],
    }
