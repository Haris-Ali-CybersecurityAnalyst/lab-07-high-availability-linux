import csv
from collections import Counter
from statistics import mean

with open("evidence/09-failover-probe.csv") as f:
    rows = list(csv.DictReader(f))

if not rows:
    raise SystemExit("No monitoring samples found")

successful = [
    r for r in rows
    if r["http_code"] == "200"
    and r["curl_exit"] == "0"
]

failed = len(rows) - len(successful)

print("LAB 07 - FAILOVER ANALYSIS")
print("=" * 45)
print("Total requests:", len(rows))
print("Successful requests:", len(successful))
print("Failed requests:", failed)
print(f"Observed success rate: {len(successful)/len(rows)*100:.2f}%")

if successful:
    latency = [float(r["latency_seconds"]) for r in successful]
    print(f"Mean latency: {mean(latency)*1000:.2f} ms")
    print(f"Maximum latency: {max(latency)*1000:.2f} ms")

print("\nBackend distribution:")
for backend, count in Counter(
    r["backend"] for r in successful
).items():
    print(backend, count)

print("\nBackend state transitions:")
previous = None
for row in rows:
    state = (row["app01_state"], row["app02_state"])
    if state != previous:
        print(row["timestamp"], *state)
        previous = state

outage = [
    r for r in rows
    if r["app01_state"] == "DOWN"
    and r["app02_state"] == "UP"
]

outage_ok = [
    r for r in outage
    if r["curl_exit"] == "0"
    and r["http_code"] == "200"
]

print("\nRequests during confirmed APP-01 DOWN state:",
      len(outage))
print("Successful outage requests:", len(outage_ok))
print("Failed outage requests:", len(outage)-len(outage_ok))

print("\nOutage backend distribution:")
print(dict(Counter(r["backend"] for r in outage_ok)))

print("=" * 45)
