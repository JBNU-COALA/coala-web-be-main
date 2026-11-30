#!/usr/bin/env python3
"""Run full backend regression against owned disposable PostgreSQL/Redis containers.

Linux/macOS: python3 scripts/run-regression.py
Windows + WSL Docker: python scripts/run-regression.py --docker-wsl Ubuntu-24.04
No application dotenv, credentials, persistent volumes or remote Docker endpoints are used.
"""
import argparse
import os
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTGRES = "postgres:16.15-bookworm@sha256:5264710be20f409750ac6dc4e5706dcef929c87e241605463f0f9aefa932a8d9"
REDIS = "redis:8.6.1@sha256:5cb00b0f236e286254ce9f3eea989b00bb69d04fb9b6c9a9d0b07e588e49f44e"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docker-wsl", help="WSL distribution providing local Docker on Windows")
    parser.add_argument("--postgres-port", type=int, default=15432)
    parser.add_argument("--redis-port", type=int, default=16379)
    parser.add_argument("--require-private-fixtures", action="store_true",
                        help="Also fail when either private education release fixture is unavailable")
    args = parser.parse_args()
    docker = (["wsl", "-d", args.docker_wsl, "--", "docker"] if args.docker_wsl else ["docker"])
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}

    def command(parts, **kwargs):
        captured = kwargs.pop("capture_output", False)
        kwargs.setdefault("text", True)
        kwargs.setdefault("encoding", "utf-8")
        kwargs.setdefault("errors", "replace")
        result = subprocess.run(parts, check=False, capture_output=True, cwd=ROOT, **flags, **kwargs)
        if not captured or result.returncode:
            print(result.stdout, end="", flush=True)
            print(result.stderr, end="", file=sys.stderr, flush=True)
        result.check_returncode()
        return result

    endpoint = command(docker + ["context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
                       capture_output=True, text=True).stdout.strip()
    if os.environ.get("DOCKER_HOST") or not endpoint.startswith(("unix://", "npipe://")):
        raise SystemExit("Use a local Docker context without DOCKER_HOST for disposable regression.")
    for port in (args.postgres_port, args.redis_port):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))  # Refuse occupied ports; never reuse an existing service.
    prefix = "coala-regression-" + uuid.uuid4().hex[:12]
    owned = []
    keepalive = None
    try:
        pg = prefix + "-pg"
        command(docker + ["run", "-d", "--name", pg, "--label", "coala.purpose=regression",
                         "--tmpfs", "/var/lib/postgresql/data", "-p", f"127.0.0.1:{args.postgres_port}:5432",
                         "-e", "POSTGRES_USER=coala_test", "-e", "POSTGRES_PASSWORD=synthetic-test-only",
                         "-e", "POSTGRES_DB=coala_regression", POSTGRES])
        owned.append(pg)
        # An active WSL process prevents idle distro shutdown during native Windows Gradle tests.
        if args.docker_wsl:
            keepalive = subprocess.Popen(docker + ["wait", pg], stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, **flags)
        redis = prefix + "-redis"
        command(docker + ["run", "-d", "--name", redis, "--label", "coala.purpose=regression",
                         "-p", f"127.0.0.1:{args.redis_port}:6379", REDIS,
                         "redis-server", "--save", "", "--appendonly", "no"])
        owned.append(redis)
        for service, health in ((pg, ["pg_isready", "-U", "coala_test", "-d", "coala_regression"]),
                                (redis, ["redis-cli", "ping"])):
            deadline = time.monotonic() + 60
            while True:
                result = subprocess.run(docker + ["exec", service] + health, check=False, capture_output=True, **flags)
                if result.returncode == 0:
                    break
                if time.monotonic() >= deadline:
                    raise RuntimeError(f"Disposable service did not become healthy: {service}")
                time.sleep(0.5)
        env = os.environ.copy()
        env.update(COALA_TEST_POSTGRES_URL=f"jdbc:postgresql://127.0.0.1:{args.postgres_port}/coala_regression",
                   COALA_TEST_POSTGRES_USER="coala_test", COALA_TEST_POSTGRES_PASSWORD="synthetic-test-only",
                   CHAT_REDIS_TEST_PORT=str(args.redis_port))
        env.pop("CHAT_REDIS_TEST_EXECUTABLE", None)
        gradle = [str(ROOT / "gradlew.bat")] if os.name == "nt" else ["bash", "./gradlew"]
        command(gradle + ["--no-daemon", "cleanTest", "test", "spotlessCheck", "-PfullRegression"], env=env)
        if args.require_private_fixtures:
            env["COALA_REQUIRE_PRIVATE_FIXTURES"] = "1"
        command([sys.executable, "scripts/verify-regression.py"], env=env)
    finally:
        for container in reversed(owned):
            subprocess.run(docker + ["rm", "-f", container], check=False, **flags)
        if keepalive is not None:
            keepalive.wait(timeout=15)


if __name__ == "__main__":
    main()
