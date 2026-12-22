"""Recount the published results from the raw request data of the lab."""

import csv
import math
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parents[1] / "evidence" / "data"


def rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_outage():
    probe = rows("09-failover-probe.csv")
    ok = [r for r in probe if r["http_code"] == "200" and r["curl_exit"] == "0"]
    assert (len(ok), len(probe)) == (89, 90)
    down = [r for r in probe if r["app01_state"] == "DOWN"]
    assert len(down) == 16
    assert all(r["http_code"] == "200" and r["backend"] == "app-02" for r in down)


def test_load():
    load = rows("15-load-20261205-065936.csv")
    assert len(load) == 300
    assert all(r["http_code"] == "200" for r in load)
    assert Counter(r["backend"] for r in load) == {"app-01": 150, "app-02": 150}
    latency = sorted(float(r["latency_ms"]) for r in load)
    assert round(latency[math.ceil(0.95 * len(latency)) - 1], 2) == 41.45


def test_upgrade_kept_serving_from_the_other_server():
    upgrade = rows("15-monitor-20261205-064709.csv")
    assert len(upgrade) == 303
    assert all(r["http_code"] == "200" for r in upgrade)
    assert {r["backend"] for r in upgrade[26:132]} == {"app-02"}
    assert {r["backend"] for r in upgrade[166:259]} == {"app-01"}


def test_failed_first_upgrade_lost_no_request():
    first = rows("15-monitor-20261205-061653.csv")
    assert len(first) == 1144
    assert all(r["http_code"] == "200" for r in first)
