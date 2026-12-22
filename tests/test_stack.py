"""Run the real HAProxy and Nginx templates on localhost and break a backend.

Needs the haproxy, nginx and openssl binaries. No root and no virtual machines.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Environment(loader=FileSystemLoader(ROOT / "ansible/templates"),
                        undefined=StrictUndefined, trim_blocks=True, keep_trailing_newline=True)
pytestmark = pytest.mark.skipif(
    not (shutil.which("haproxy") and shutil.which("nginx")), reason="haproxy and nginx required")


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for(condition, seconds=15):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return
        time.sleep(0.1)
    raise AssertionError("Condition was not met in time")


class Stack:
    def __init__(self, base: Path) -> None:
        self.base, self.nginx = base, {}
        self.http, self.https = free_port(), free_port()
        self.socket = base / "h.sock"
        self.ca = base / "pki/ca.crt"
        self.backends = [{"name": n, "address": "127.0.0.1", "port": free_port()}
                         for n in ("app-01", "app-02")]
        subprocess.run([ROOT / "scripts/make_ca.sh", "localhost", base / "pki"], check=True)
        for backend in self.backends:
            self.start_app(backend["name"])
        config = base / "haproxy.cfg"
        config.write_text(TEMPLATES.get_template("haproxy.cfg.j2").render(
            haproxy_http_port=self.http, haproxy_https_port=self.https,
            haproxy_certificate=base / "pki/site.pem", haproxy_socket=self.socket,
            haproxy_backends=self.backends, app_port=0))
        self.log = open(base / "haproxy.log", "w")
        self.haproxy = subprocess.Popen(["haproxy", "-db", "-f", config],
                                        stdout=self.log, stderr=self.log)
        wait_for(lambda: self.states() == {"app-01": "UP", "app-02": "UP"})

    def start_app(self, name: str, release: str = "1.0") -> None:
        home = self.base / name
        (home / "www").mkdir(parents=True, exist_ok=True)
        port = next(b["port"] for b in self.backends if b["name"] == name)
        (home / "www/index.html").write_text(
            TEMPLATES.get_template("index.html.j2").render(release_version=release))
        site = TEMPLATES.get_template("nginx-site.conf.j2").render(
            app_port=f"127.0.0.1:{port}", app_root=home / "www", backend_name=name,
            release_version=release)
        # As root, workers would switch to a user that cannot read tmp_path.
        user = "user root;" if os.geteuid() == 0 else ""
        (home / "nginx.conf").write_text(
            f"{user}\npid {home}/pid;\nerror_log {home}/error.log;\ndaemon off;\n"
            f"events {{}}\nhttp {{\naccess_log off;\n{site}\n}}\n")
        self.nginx[name] = subprocess.Popen(
            ["nginx", "-e", home / "error.log", "-p", home, "-c", home / "nginx.conf"])

    def stop_app(self, name: str) -> None:
        self.nginx[name].terminate()
        self.nginx[name].wait(10)

    def command(self, text: str) -> str:
        with socket.socket(socket.AF_UNIX) as sock:
            sock.connect(str(self.socket))
            sock.sendall(text.encode() + b"\n")
            return b"".join(iter(lambda: sock.recv(4096), b"")).decode()

    def states(self) -> dict:
        try:
            rows = [r.split(",") for r in self.command("show stat").splitlines() if r]
        except OSError:
            return {}
        return {r[1]: r[17] for r in rows if r[0] == "app" and r[1] != "BACKEND"}

    def probe(self, *args) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, ROOT / "scripts/https_probe.py", f"https://localhost:{self.https}/",
             "--ca", self.ca, *map(str, args)], stdout=subprocess.PIPE, text=True)

    def close(self) -> None:
        for process in [self.haproxy, *self.nginx.values()]:
            process.terminate()
            process.wait(10)
        self.log.close()


@pytest.fixture
def stack(tmp_path):
    running = Stack(tmp_path)
    yield running
    running.close()


def result(process: subprocess.Popen) -> dict:
    return json.loads(process.communicate(timeout=60)[0])


def test_balanced_https_and_redirect(stack):
    report = result(stack.probe("-n", 100, "--workers", 10))
    assert report["successful"] == 100
    assert report["backends"] == {"app-01": 50, "app-02": 50}

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None

    with pytest.raises(urllib.error.HTTPError) as caught:
        urllib.request.build_opener(NoRedirect).open(f"http://localhost:{stack.http}/x")
    assert caught.value.code == 301
    assert caught.value.headers["Location"].startswith("https://")


def test_backend_outage_and_recovery(stack):
    stack.stop_app("app-01")
    wait_for(lambda: stack.states()["app-01"].startswith("DOWN"))
    report = result(stack.probe("-n", 16))
    assert report["successful"] == 16
    assert report["backends"] == {"app-02": 16}

    stack.start_app("app-01")
    wait_for(lambda: stack.states()["app-01"] == "UP")
    assert set(result(stack.probe("-n", 10))["backends"]) == {"app-01", "app-02"}


def test_drained_rolling_upgrade_loses_no_requests(stack):
    probe = stack.probe("-n", 200, "--interval", 0.04)
    for name in ("app-01", "app-02"):
        stack.command(f"set server app/{name} state drain")
        time.sleep(0.5)
        stack.stop_app(name)
        stack.start_app(name, release="2.0")
        stack.command(f"set server app/{name} state ready")
        wait_for(lambda name=name: stack.states()[name] == "UP")
    assert result(probe)["successful"] == 200
