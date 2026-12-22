![High-Availability Linux Hosting](assets/banner.png)

# High-Availability Linux Hosting

![Status](https://img.shields.io/badge/status-completed-2ea44f)
[![Checks](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-07-high-availability-linux/actions/workflows/checks.yml/badge.svg)](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-07-high-availability-linux/actions/workflows/checks.yml)

A three-node web platform on Ubuntu Server: HAProxy with TLS in front of two Nginx nodes, built and upgraded with Ansible, and tested by breaking it.

> [!NOTE]
> **How to read this repository.** The results are the ones recorded in the original lab. The code is a clean reference version of the design, prepared for publication with example names and addresses. It is not an export of the original environment. Lab evidence is listed in [`evidence/`](evidence/) and is added only after it has been sanitised.

## Architecture

![Three-node architecture](assets/architecture.png)

## Recorded results

![Recorded results: request success in four tests](assets/results.png)

| Test | Successful requests | Success |
|---|---:|---:|
| Concurrent load, 10 workers | 300/300 | 100% |
| Backend stopped during the test | 89/90 | **98.89%** |
| After HAProxy marked the backend DOWN | 16/16 | 100% |
| Rolling upgrade to v2.0 | 303/303 | 100% |

The load test reached 387.57 requests per second with a P95 latency of 41.45 ms and a 50:50 split. It was a short test on local virtual machines, so it is not a capacity figure.

## Failover: where the lost request went

![Failover timeline](assets/failover.png)

HAProxy needs a few failed health checks before it takes a server out. Until then it can still send a request there. Faster checks shorten that window but react to brief stalls, so the interval is a trade-off and not a number to minimise. The failed node came back into service without manual work.

## Zero-loss upgrades

A planned change does not have to share that window, because the load balancer can be told first.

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

## Run the whole stack on one machine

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
| [`ansible/site.yml`](ansible/site.yml) | Builds all three nodes |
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
- The Ansible playbooks pass `ansible-lint` and a syntax check. In this version, only the templates and scripts have been run.

## Related labs

- [Lab 06: Linux Fleet Management](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-06-linux-fleet-management) is the server baseline.
- [Lab 08: Observability](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-08-enterprise-observability) monitors these three nodes.

---

**Haris Ali** · [GitHub](https://github.com/Haris-Ali-CybersecurityAnalyst) · [LinkedIn](https://www.linkedin.com/in/harisali-infosec) · [All labs](https://github.com/Haris-Ali-CybersecurityAnalyst/cybersecurity-labs-portfolio)
