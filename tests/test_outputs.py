import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ACCESS_LOG = Path("/app/access.log")
OUTPUT = Path("/app/log_report.json")

LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+HTTP/[^\"]+"\s+'
    r'(?P<status>\d{3})\s+(?P<size>\S+)'
)


def parse_access_log():
    rows = []

    for line in ACCESS_LOG.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue

        match = LOG_PATTERN.match(line)
        if not match:
            continue

        timestamp = datetime.strptime(match.group("timestamp"), "%d/%b/%Y:%H:%M:%S %z")
        hour = (
            timestamp.astimezone(timezone.utc)
            .replace(minute=0, second=0, microsecond=0)
            .isoformat()
            .replace("+00:00", "Z")
        )

        rows.append(
            {
                "ip": match.group("ip"),
                "method": match.group("method"),
                "path": match.group("path"),
                "status": match.group("status"),
                "hour": hour,
            }
        )

    return rows


def load_report():
    return json.loads(OUTPUT.read_text(encoding="utf-8"))


def top_items(counter, key_name):
    return [
        {key_name: key, "count": count}
        for key, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:5]
    ]


def expected_report():
    rows = parse_access_log()

    return {
        "total_requests": len(rows),
        "status_counts": dict(sorted(Counter(row["status"] for row in rows).items())),
        "method_counts": dict(sorted(Counter(row["method"] for row in rows).items())),
        "top_client_ips": top_items(Counter(row["ip"] for row in rows), "ip"),
        "top_paths": top_items(Counter(row["path"] for row in rows), "path"),
        "hourly_request_counts": dict(sorted(Counter(row["hour"] for row in rows).items())),
    }


def test_output_file_exists_and_is_valid_json():
    """Success criterion 1: Create /app/log_report.json as a valid JSON file."""
    assert OUTPUT.exists(), "/app/log_report.json was not created"

    try:
        load_report()
    except json.JSONDecodeError as exc:
        raise AssertionError("/app/log_report.json is not valid JSON") from exc


def test_report_has_exact_required_schema():
    """Success criterion 2: The JSON object must use exactly the required top-level keys and value shapes."""
    report = load_report()

    assert isinstance(report, dict)
    assert set(report.keys()) == {
        "total_requests",
        "status_counts",
        "method_counts",
        "top_client_ips",
        "top_paths",
        "hourly_request_counts",
    }

    assert isinstance(report["total_requests"], int)
    assert isinstance(report["status_counts"], dict)
    assert isinstance(report["method_counts"], dict)
    assert isinstance(report["hourly_request_counts"], dict)
    assert isinstance(report["top_client_ips"], list)
    assert isinstance(report["top_paths"], list)

    for item in report["top_client_ips"]:
        assert set(item.keys()) == {"ip", "count"}
        assert isinstance(item["ip"], str)
        assert isinstance(item["count"], int)

    for item in report["top_paths"]:
        assert set(item.keys()) == {"path", "count"}
        assert isinstance(item["path"], str)
        assert isinstance(item["count"], int)


def test_aggregate_counts_match_access_log():
    """Success criterion 3: total_requests, status_counts, method_counts, and hourly_request_counts must exactly match /app/access.log."""
    report = load_report()
    expected = expected_report()

    assert report["total_requests"] == expected["total_requests"]
    assert report["status_counts"] == expected["status_counts"]
    assert report["method_counts"] == expected["method_counts"]
    assert report["hourly_request_counts"] == expected["hourly_request_counts"]


def test_top_lists_match_access_log_and_sorting_rules():
    """Success criterion 4: top_client_ips and top_paths must contain the top five items sorted by count descending, then value ascending."""
    report = load_report()
    expected = expected_report()

    assert report["top_client_ips"] == expected["top_client_ips"]
    assert report["top_paths"] == expected["top_paths"]
