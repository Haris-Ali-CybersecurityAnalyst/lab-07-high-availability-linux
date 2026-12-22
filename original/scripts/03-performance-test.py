import csv
import ssl
import time
import math
import sys
import urllib.request
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from statistics import mean

URL = "https://192.0.2.10/"
REQUESTS = 300
WORKERS = 10

mode = sys.argv[1] if len(sys.argv) > 1 else "load"

if mode not in ("load", "monitor"):
    raise SystemExit("Use load or monitor")

context = ssl.create_default_context(
    cafile="configs/lab07-ca.crt"
)

def probe(number):
    start = time.perf_counter()
    code = 0
    backend = "unknown"
    error = ""

    try:
        with urllib.request.urlopen(
            URL, context=context, timeout=5
        ) as response:
            code = response.status
            backend = response.headers.get(
                "X-Backend", "unknown"
            )
            response.read()

    except Exception as exc:
        error = str(exc)

    latency = (time.perf_counter() - start) * 1000

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request": number,
        "http_code": code,
        "backend": backend,
        "latency_ms": round(latency, 3),
        "error": error
    }

rows = []
started = time.perf_counter()

stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%d-%H%M%S"
)

filename = f"evidence/15-{mode}-{stamp}.csv"

with open(filename, "w", newline="") as file:
    fields = [
        "timestamp", "request", "http_code",
        "backend", "latency_ms", "error"
    ]

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    def record(row):
        rows.append(row)
        writer.writerow(row)
        file.flush()

    try:
        if mode == "load":
            with ThreadPoolExecutor(
                max_workers=WORKERS
            ) as pool:
                for row in pool.map(
                    probe, range(1, REQUESTS + 1)
                ):
                    record(row)
        else:
            number = 1
            while True:
                row = probe(number)
                record(row)
                print(
                    row["timestamp"],
                    row["http_code"],
                    row["backend"],
                    row["latency_ms"],
                    flush=True
                )
                number += 1
                time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")

duration = time.perf_counter() - started

successful = [
    row for row in rows
    if row["http_code"] == 200 and not row["error"]
]

print("\nLAB 07 - PERFORMANCE REPORT")
print("=" * 45)
print("Mode:", mode)
print("Total requests:", len(rows))
print("Successful:", len(successful))
print("Failed:", len(rows) - len(successful))
print(f"Duration: {duration:.2f} seconds")

if rows:
    print(f"Success rate: {len(successful)/len(rows)*100:.2f}%")
    print(f"Throughput: {len(rows)/duration:.2f} requests/sec")

if successful:
    latency = sorted(
        row["latency_ms"] for row in successful
    )

    def percentile(p):
        return latency[math.ceil(p * len(latency))-1]

    print(f"Mean latency: {mean(latency):.2f} ms")
    print(f"P50 latency: {percentile(0.50):.2f} ms")
    print(f"P95 latency: {percentile(0.95):.2f} ms")
    print(f"P99 latency: {percentile(0.99):.2f} ms")
    print(f"Maximum latency: {max(latency):.2f} ms")

print("\nBackend distribution:")
print(dict(Counter(
    row["backend"] for row in successful
)))

print("\nCSV evidence:", filename)
print("=" * 45)
