#!/bin/bash
set -uo pipefail

echo "timestamp,curl_exit,http_code,latency_seconds,backend,app01_state,app02_state"

for i in $(seq 1 90)
do
    states=$(printf 'show stat\n' |
        sudo -n socat -T 2 - UNIX-CONNECT:/run/haproxy/admin.sock |
        awk -F, '
        $1=="web_backends" && $2=="app-01" {a=$18}
        $1=="web_backends" && $2=="app-02" {b=$18}
        END {
            if(a=="") a="UNKNOWN"
            if(b=="") b="UNKNOWN"
            print a "," b
        }')

    timestamp=$(date -u +%Y-%m-%dT%H:%M:%S.%3NZ)

    result=$(curl --cacert configs/lab07-ca.crt \
        --silent --show-error --max-time 3 \
        -o /dev/null \
        -w '%{http_code},%{time_total},%header{x-backend}' \
        https://192.0.2.10/ \
        2>>evidence/09-failover-errors.txt)

    rc=$?

    printf '%s,%s,%s,%s\n' \
        "$timestamp" "$rc" "$result" "$states"

    sleep 1
done
