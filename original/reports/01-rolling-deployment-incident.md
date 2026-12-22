# INC-LNX-003 - Ansible SSH Authentication Failure

## Incident
Initial rolling deployments failed during Ansible
fact gathering with Permission denied (publickey).

## Investigation
Both application servers remained healthy.
The SSH authentication agent was unavailable.
Neither application was upgraded during the failed run.

## Corrective Action
Started the SSH agent and loaded the existing
passphrase-protected Ed25519 automation key.

## Validation
Retried the rolling deployment.
Both backends successfully served Version 2.0.
Backend health and HTTPS traffic distribution were verified.

## Preventive Action
Verify SSH agent availability and Ansible connectivity
before draining application servers.

## Security Impact
No SSH authentication restrictions were removed.
No passwordless root access was introduced.
