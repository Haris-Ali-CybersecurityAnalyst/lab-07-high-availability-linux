# Operations runbook

`SOCK=/run/haproxy/admin.sock` in every command below.

## A backend is DOWN

```bash
echo "show servers state app" | sudo socat stdio $SOCK
curl -i http://<node>:8080/health              # from the load balancer
ssh <node> 'systemctl status nginx; sudo nginx -t; sudo ufw status'
```

| Result | Likely cause |
|---|---|
| Connection refused | Nginx is stopped |
| Timeout | Firewall rule or network |
| Not 200 | Nginx runs with the wrong site |

Users are served by the other node, so there is time to diagnose. After the fix, HAProxy returns the node by itself.

## Take a node out for maintenance

```bash
echo "set server app/app-01 state drain" | sudo socat stdio $SOCK
# work on the node, then:
echo "set server app/app-01 state ready" | sudo socat stdio $SOCK
```

Never drain both nodes.

## A rollout failed

The failed node is drained, and the other node still serves the old version. To go back, deploy the old version again:

```bash
ansible-playbook rolling-deploy.yml -e release_version=1.0
```

## The SSH agent has no key

Ansible reports `Permission denied (publickey)` for every host, although SSH worked earlier.

```bash
ssh-add -l || eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
ansible all -m ansible.builtin.ping
```

## Renew the certificate

```bash
openssl s_client -connect ha-lab.example:443 </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

Issue a new server certificate from the same CA, replace `pki/site.pem`, and run `site.yml`. HAProxy reloads without closing its listening ports. Clients do not need a new CA certificate.

## Keep evidence

```bash
scripts/seal_evidence.sh seal evidence
scripts/seal_evidence.sh verify evidence
```

Digests show later changes only if `SHA256SUMS` is kept somewhere the editor of the files cannot change, such as a signed commit.
