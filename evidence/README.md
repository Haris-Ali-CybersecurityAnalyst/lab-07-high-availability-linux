# Evidence

Each row links a recorded result to the file that proves it. **Pending** means that the result was recorded in the lab, but the file has not been sanitised and added here yet.

| Result | File to add | Status |
|---|---|---|
| 300/300 and 387.57 requests per second | `01-benchmark.json` | Pending |
| 89/90 during the outage | `02-outage-monitor.jsonl` | Pending |
| 16/16 after DOWN | `03-post-failover.txt` | Pending |
| Backend returned automatically | `04-haproxy-log.txt` | Pending |
| 303/303 during the upgrade | `05-rolling-upgrade.jsonl` | Pending |
| 31 files with SHA-256 digests | `SHA256SUMS` | Pending |

## Before a file is added

1. Remove subscription, tenant, object and workspace IDs, public IP addresses, email addresses, user names, tokens and keys. Cover them with a solid box. Blur can be reversed.
2. Check the browser address bar, the tabs and the account menu in every screenshot.
3. Remove image metadata: `exiftool -all= image.png`.
4. Give the date and the tool version in the file or beside it.
