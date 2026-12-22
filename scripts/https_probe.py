#!/usr/bin/env python3
"""Measure availability, latency and backend distribution over HTTPS.

Monitor (one request at a time):  https_probe.py URL --ca pki/ca.crt -n 90 --interval 0.5
Benchmark (concurrent workers):   https_probe.py URL --ca pki/ca.crt -n 300 --workers 10

Exit status is 0 only if every request succeeded.
"""

import argparse
import json
import math
import ssl
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import UTC, datetime


@dataclass
class Sample:
    time: str
    ok: bool
    status: int | None
    ms: float
    backend: str | None
    error: str | None


def request(url: str, context: ssl.SSLContext, host: str | None, timeout: float) -> Sample:
    started, stamp = time.perf_counter(), datetime.now(UTC).isoformat(timespec="milliseconds")
    status = backend = error = None
    try:
        call = urllib.request.Request(url, headers={"Host": host} if host else {})
        with urllib.request.urlopen(call, timeout=timeout, context=context) as response:
            response.read()
            status, backend = response.status, response.headers.get("X-Backend")
    except urllib.error.HTTPError as exc:
        status, error = exc.code, f"HTTP {exc.code}"
    except OSError as exc:
        error = str(exc)
    ms = round((time.perf_counter() - started) * 1000, 2)
    return Sample(stamp, status == 200, status, ms, backend, error)


def percentile(values: list[float], percent: float) -> float:
    """Nearest-rank percentile."""
    ordered = sorted(values)
    return ordered[max(0, math.ceil(percent / 100 * len(ordered)) - 1)]


def summarise(samples: list[Sample], elapsed: float) -> dict:
    good = [s for s in samples if s.ok]
    latency = [s.ms for s in good]
    return {
        "requests": len(samples),
        "successful": len(good),
        "success_percent": round(100 * len(good) / len(samples), 2),
        "requests_per_second": round(len(samples) / elapsed, 2),
        "p50_ms": percentile(latency, 50) if latency else None,
        "p95_ms": percentile(latency, 95) if latency else None,
        "backends": dict(Counter(s.backend for s in good)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("url")
    parser.add_argument("--ca", required=True, help="CA certificate that signed the server")
    parser.add_argument("--host", help="value for the Host header")
    parser.add_argument("-n", "--requests", type=int, default=100)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--interval", type=float, default=0, help="seconds between requests")
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--log", help="write every sample to this JSON Lines file")
    args = parser.parse_args()

    context = ssl.create_default_context(cafile=args.ca)
    started = time.perf_counter()
    with ThreadPoolExecutor(args.workers) as pool:
        jobs = []
        for _ in range(args.requests):
            jobs.append(pool.submit(request, args.url, context, args.host, args.timeout))
            if args.interval:
                time.sleep(args.interval)
        samples = [job.result() for job in jobs]
    summary = summarise(samples, time.perf_counter() - started)

    if args.log:
        with open(args.log, "w", encoding="utf-8") as handle:
            handle.writelines(json.dumps(asdict(s)) + "\n" for s in samples)
    print(json.dumps(summary, indent=2))
    return 0 if summary["successful"] == summary["requests"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
