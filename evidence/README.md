# Evidence

All 31 evidence files from the lab, recorded on 5 December 2026.

| Result | File |
|---|---|
| Three nodes connected | [`01-infrastructure-baseline.txt`](logs/01-infrastructure-baseline.txt), [`02-three-node-connectivity.txt`](logs/02-three-node-connectivity.txt) |
| Nginx deployed and healthy | [`03-nginx-app01-deployment.txt`](logs/03-nginx-app01-deployment.txt), [`04-nginx-app02-deployment.txt`](logs/04-nginx-app02-deployment.txt), [`05-backend-validation.txt`](logs/05-backend-validation.txt) |
| Even load balancing | [`06-load-balancing-requests.txt`](logs/06-load-balancing-requests.txt), [`07-haproxy-statistics.csv`](data/07-haproxy-statistics.csv) |
| TLS and redirect | [`08-haproxy-tls-validation.txt`](logs/08-haproxy-tls-validation.txt) |
| Outage, 89/90 | [`09-failover-probe.csv`](data/09-failover-probe.csv), [`09-failover-errors.txt`](logs/09-failover-errors.txt), [`10-failover-analysis.txt`](logs/10-failover-analysis.txt), [`13-app01-outage-timeline.txt`](logs/13-app01-outage-timeline.txt), [`14-haproxy-failover-events.txt`](logs/14-haproxy-failover-events.txt) |
| Recovery | [`11-post-recovery-statistics.csv`](data/11-post-recovery-statistics.csv), [`12-post-recovery-distribution.txt`](logs/12-post-recovery-distribution.txt) |
| Load test, 300/300 | [`15-load-20261205-065936.csv`](data/15-load-20261205-065936.csv), [`16-load-test-summary.txt`](logs/16-load-test-summary.txt) |
| Earlier load run | [`15-load-20261205-061544.csv`](data/15-load-20261205-061544.csv) |
| Failed first upgrade | [`17-rolling-deployment-monitor.txt`](logs/17-rolling-deployment-monitor.txt), [`18a-app01-failed-upgrade.txt`](logs/18a-app01-failed-upgrade.txt), [`19a-app02-failed-upgrade.txt`](logs/19a-app02-failed-upgrade.txt), [`20a-initial-release-validation.txt`](logs/20a-initial-release-validation.txt), [`15-monitor-20261205-061653.csv`](data/15-monitor-20261205-061653.csv), [`15-monitor-20261205-064647.csv`](data/15-monitor-20261205-064647.csv) |
| Successful upgrade, 303/303 | [`15-monitor-20261205-064709.csv`](data/15-monitor-20261205-064709.csv), [`17b-rolling-deployment-retest.txt`](logs/17b-rolling-deployment-retest.txt), [`17c-rolling-deployment-summary.txt`](logs/17c-rolling-deployment-summary.txt), [`18-app01-rolling-upgrade.txt`](logs/18-app01-rolling-upgrade.txt), [`19-app02-rolling-upgrade.txt`](logs/19-app02-rolling-upgrade.txt), [`20-release-validation.txt`](logs/20-release-validation.txt) |
| Final check | [`21-final-operational-verification.txt`](logs/21-final-operational-verification.txt) |

## What was changed before publication

- Personal names, email addresses, subscription, tenant, object and resource IDs were replaced. The same original value always gets the same placeholder within a repository, so records can still be matched.
- Public addresses became `203.0.113.x`, and the lab's home network became `192.0.2.x`. Both ranges are reserved for documentation.
- In screenshots, private details are covered with solid boxes.
- Results, times, status codes and counts were not changed.
- Server accounts were renamed to `secadmin`, `appadmin1` and `appadmin2`.
