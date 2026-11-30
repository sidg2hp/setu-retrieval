"""Reproduce from a local Git clone and a newly created isolated database."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid

import psycopg
from psycopg import sql

from setu.db import make_engine
from setu.encoders import ROOT

started = time.perf_counter()
workspace = ROOT.parents[1] / "work"
workspace.mkdir(exist_ok=True)
checkout = workspace / f"setu-repro-{uuid.uuid4().hex[:8]}"
subprocess.run(["git", "clone", "--quiet", "--no-hardlinks", str(ROOT), str(checkout)], check=True)
url = make_engine().url
database = "setu_repro_" + uuid.uuid4().hex[:12]
admin_url = (
    url.set(database="postgres")
    .render_as_string(hide_password=False)
    .replace("postgresql+psycopg://", "postgresql://", 1)
)
with psycopg.connect(admin_url, autocommit=True) as connection:
    connection.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database)))
environment = {
    **os.environ,
    "PYTHONPATH": str(checkout / "src"),
    "SETU_DATABASE_URL": url.set(database=database).render_as_string(hide_password=False),
    "SETU_TEST_DATABASE_URL": url.set(database=database).render_as_string(hide_password=False),
}
commands = [
    [sys.executable, "-m", "setu.cli", "validate-data"],
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    [sys.executable, "-m", "setu.cli", "prepare"],
    [sys.executable, "-m", "setu.cli", "seed"],
    [sys.executable, "-m", "pytest", "-q"],
]
results = []
published_before = {
    str(path.relative_to(checkout)): hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (checkout / "artifacts/reports").glob("*.json*")
}
try:
    for command in commands:
        result = subprocess.run(
            command,
            cwd=checkout,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        results.append(
            {
                "command": " ".join(command[1:]),
                "exit_code": result.returncode,
                "output_tail": result.stdout[-1800:] + result.stderr[-500:],
            }
        )
        if result.returncode != 0:
            raise RuntimeError(f"Fresh-checkout command failed: {results[-1]}")
    for command in [
        ["npm.cmd" if os.name == "nt" else "npm", "ci"],
        ["npm.cmd" if os.name == "nt" else "npm", "run", "build"],
    ]:
        result = subprocess.run(
            command,
            cwd=checkout / "web",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        results.append(
            {
                "command": " ".join(command),
                "exit_code": result.returncode,
                "output_tail": result.stdout[-800:] + result.stderr[-300:],
            }
        )
        if result.returncode != 0:
            raise RuntimeError(f"Fresh frontend setup failed: {results[-1]}")
finally:
    with psycopg.connect(admin_url, autocommit=True) as connection:
        connection.execute(
            sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(database))
        )
published_after = {
    str(path.relative_to(checkout)): hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (checkout / "artifacts/reports").glob("*.json*")
}
assert published_before == published_after, "Normal setup overwrote published research evidence"
report = {
    "status": "passed",
    "published_reports_unchanged": True,
    "git_sha": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=checkout, text=True
    ).strip(),
    "elapsed_s": time.perf_counter() - started,
    "commands": results,
    "isolation": "fresh Git clone, fresh PostgreSQL database, fresh frontend node_modules",
    "reused": "existing pinned Python dependency environment and downloaded Hub weights",
    "limitation": "This verifies application reconstruction, not a second OS installation",
}
(ROOT / "artifacts/reports/fresh-checkout.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
