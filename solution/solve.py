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


def parse_rows():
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


def top_items(counter, key_name):
    return [
        {key_name: key, "count": count}
        for key, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:5]
    ]


def main():
    rows = parse_rows()
    report = {
        "total_requests": len(rows),
        "status_counts": dict(sorted(Counter(row["status"] for row in rows).items())),
        "method_counts": dict(sorted(Counter(row["method"] for row in rows).items())),
        "top_client_ips": top_items(Counter(row["ip"] for row in rows), "ip"),
        "top_paths": top_items(Counter(row["path"] for row in rows), "path"),
        "hourly_request_counts": dict(sorted(Counter(row["hour"] for row in rows).items())),
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
