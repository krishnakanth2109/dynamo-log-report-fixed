# Log Report Task

You are given an Apache-style access log at:

```text
/app/access.log
```

Create a JSON report at:

```text
/app/log_report.json
```

## Required output

The file `/app/log_report.json` must be valid JSON.

The JSON must be one object with exactly these top-level keys and no extra top-level keys:

```json
{
  "total_requests": 0,
  "status_counts": {},
  "method_counts": {},
  "top_client_ips": [],
  "top_paths": [],
  "hourly_request_counts": {}
}
```

## Log format

Parse every valid non-empty line in `/app/access.log`.

Each valid line follows this format:

```text
IP - - [DD/Mon/YYYY:HH:MM:SS +0000] "METHOD PATH HTTP/VERSION" STATUS SIZE
```

Additional fields after `SIZE`, such as referrer or user agent, may be ignored.

## Success criteria

1. Create `/app/log_report.json` as a valid JSON file.

2. The JSON object must use exactly these top-level keys:

   - `total_requests`
   - `status_counts`
   - `method_counts`
   - `top_client_ips`
   - `top_paths`
   - `hourly_request_counts`

3. The aggregate count values must exactly match `/app/access.log`:

   - `total_requests`: integer count of valid parsed log lines.
   - `status_counts`: object mapping HTTP status-code strings to integer counts.
   - `method_counts`: object mapping HTTP method strings to integer counts.
   - `hourly_request_counts`: object mapping UTC hourly buckets to integer counts.

   Hourly bucket keys must use this exact format:

   ```text
   YYYY-MM-DDTHH:00:00Z
   ```

4. The top lists must exactly match `/app/access.log`:

   - `top_client_ips`: list of objects.
   - Each object in `top_client_ips` must have exactly these keys:
     - `ip`
     - `count`
   - `top_paths`: list of objects.
   - Each object in `top_paths` must have exactly these keys:
     - `path`
     - `count`
   - Each list must contain at most five items.
   - Items must be sorted by `count` descending.
   - If two items have the same count, sort by the IP or path string ascending.
