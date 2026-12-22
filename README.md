![High-Availability Linux Hosting](assets/banner.png)

# High-Availability Linux Hosting

![Status](https://img.shields.io/badge/status-completed-2ea44f)
[![Checks](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-07-high-availability-linux/actions/workflows/checks.yml/badge.svg)](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-07-high-availability-linux/actions/workflows/checks.yml)

A three-node web platform on Ubuntu Server: HAProxy with TLS in front of two Nginx nodes, built and upgraded with Ansible, and tested by breaking it.

> [!NOTE]
> **How to read this repository.** [`original/`](original/) holds the HAProxy configuration, playbook and test scripts used in the lab. [`evidence/`](evidence/) holds what the lab recorded. Account names, IDs and addresses were removed or replaced before publication, and [`evidence/README.md`](evidence/README.md) says how. The rest of the code is a separate reference version, prepared for publication after the lab.

## Architecture

![Three-node architecture](assets/architecture.png)

## Recorded results

![Recorded results: request success in four tests](assets/results.png)

| Test | Successful requests | Success | Data |
|---|---:|---:|---|
| Concurrent load, 10 workers | 300/300 | 100% | [CSV](evidence/data/15-load-20261205-065936.csv) |
| Backend stopped during the test | 89/90 | **98.89%** | [CSV](evidence/data/09-failover-probe.csv) |
| While HAProxy showed the backend DOWN | 16/16 | 100% | Same file |
| Rolling upgrade to v2.0 | 303/303 | 100% | [CSV](evidence/data/15-monitor-20261205-064709.csv) |

The load test reached 387.57 requests per second with a P95 latency of 41.45 ms and a 50:50 split. It lasted 0.77 seconds on local virtual machines, so it is not a capacity figure. The tests in this repository recount every number in this table from the raw data.

## Failover: where the lost request went

![Failover request by request](assets/failover.png)

| Time (UTC) | Event |
|---|---|
| 05:31:13 | Nginx is stopped on APP-01 |
| 05:31:13 | One request starts and gets no answer within the client's 3-second limit |
| 05:31:16 | HAProxy marks APP-01 DOWN and sends all traffic to APP-02 |
| 05:31:33 | Nginx is started |
| 05:31:36 | APP-01 passes two checks and returns without manual work |

HAProxy checked every 2 seconds and needed two failures, so for about three seconds it could still choose the stopped server. Faster checks shorten that window but react to brief stalls.

## The rolling upgrade

![Rolling upgrade request by request](assets/rolling-upgrade.png)

A planned change does not have to share that window, because traffic can be moved away first. The chart shows it in the lab data: while one server was upgraded, the other answered every request.

**The first attempt failed.** Ansible reported `Permission denied (publickey)`, because the SSH agent in that session held no key. Neither server was changed, and users kept getting answers. The key was loaded and the upgrade was run again. The lesson is to test the connection *before* taking a server out of service. ([report](original/reports/01-rolling-deployment-incident.md))

In the lab, traffic was moved with HAProxy commands typed by hand. The reference playbook does the same steps itself:

```mermaid
sequenceDiagram
    participant A as Ansible
    participant L as HAProxy
    participant N as App node
    loop One node at a time
        A->>L: Drain node
        L-->>A: No open sessions
        A->>N: Deploy and validate
        A->>N: Check health and version
        A->>L: Return node to service
        L-->>A: Node is UP
    end
```

If a check fails, the node stays drained and the rollout stops. The other node keeps serving the old version.

## Run the reference stack on one machine

The integration test starts the real HAProxy and Nginx templates on localhost, then stops a backend and performs a drained upgrade under load. It needs no virtual machines and no root.

```bash
sudo apt install haproxy nginx openssl
pip install jinja2 pytest
pytest -q
```

## Deploy to virtual machines

```bash
pip install -r requirements.txt
scripts/make_ca.sh ha-lab.example          # writes to pki/, which Git ignores
# Edit ansible/inventory/hosts.yml and ansible/group_vars/all.yml.
cd ansible
ansible-playbook site.yml --ask-become-pass
ansible-playbook rolling-deploy.yml --ask-become-pass -e release_version=2.0
```

Measure while you change things:

```bash
scripts/https_probe.py https://ha-lab.example/ --ca pki/ca.crt -n 300 --workers 10
scripts/https_probe.py https://ha-lab.example/ --ca pki/ca.crt -n 90 --interval 0.5 --log outage.jsonl
```

## Repository map

| Path | Purpose |
|---|---|
| [`original/`](original/) | **HAProxy configuration, playbook, test scripts and incident report from the lab** |
| [`evidence/`](evidence/) | All 31 evidence files |
| [`ansible/site.yml`](ansible/site.yml) | Reference build of all three nodes |
| [`ansible/rolling-deploy.yml`](ansible/rolling-deploy.yml) | Drained, one-by-one upgrade |
| [`ansible/templates/`](ansible/templates/) | HAProxy and Nginx configuration |
| [`scripts/https_probe.py`](scripts/https_probe.py) | Availability monitor and load test |
| [`scripts/make_ca.sh`](scripts/make_ca.sh) | Private CA and server certificate |
| [`scripts/seal_evidence.sh`](scripts/seal_evidence.sh) | SHA-256 digests for evidence files |
| [`tests/test_stack.py`](tests/test_stack.py) | End-to-end failover and upgrade tests |
| [`docs/runbook.md`](docs/runbook.md) | Outage, rollback and certificate procedures |

## Limits

- **The load balancer is a single point of failure.** The next step is a second HAProxy node with a shared address through Keepalived.
- The nodes were local virtual machines, so a host or network failure was not tested.
- Traffic from HAProxy to Nginx is not encrypted. The firewall limits it to the load balancer.
- Rolling back to an older version was not tested.
- The reference playbooks pass `ansible-lint` and a syntax check. Of the reference version, only the templates and scripts have been run.

## Related labs

- [Lab 06: Linux Fleet Management](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-06-linux-fleet-management) is the server baseline.
- [Lab 08: Observability](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-08-enterprise-observability) monitors these three nodes.

---

**Haris Ali** · [GitHub](https://github.com/Haris-Ali-CybersecurityAnalyst) · [LinkedIn](https://www.linkedin.com/in/harisali-infosec) · [All labs](https://github.com/Haris-Ali-CybersecurityAnalyst/cybersecurity-labs-portfolio)
