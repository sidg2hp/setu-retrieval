"""Measure real end-to-end latency and the documented overload contract."""

import concurrent.futures
import json
import statistics
import time

import httpx

from setu.encoders import ROOT

base = "http://127.0.0.1:8765"
payload = {"query": "Tara: मेरा रिफंड कब आएगा?", "method": "nandi", "top_k": 5}
durations = []
with httpx.Client(timeout=90) as client:
    first = client.post(f"{base}/api/v1/search", json=payload)
    first.raise_for_status()
    for _ in range(20):
        started = time.perf_counter()
        response = client.post(f"{base}/api/v1/search", json=payload)
        response.raise_for_status()
        durations.append((time.perf_counter() - started) * 1000)


def concurrent_search(_):
    with httpx.Client(timeout=90) as client:
        return client.post(f"{base}/api/v1/search", json=payload).status_code


with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    codes = list(pool.map(concurrent_search, range(4)))
assert all(code in {200, 429} for code in codes), codes
report = {
    "url": base,
    "method": "nandi",
    "dimension": 128,
    "samples": 20,
    "warm_p50_ms": statistics.median(durations),
    "warm_p95_ms": sorted(durations)[18],
    "first_observed_service_ms": first.json()["elapsed_ms"],
    "concurrent_requests": 4,
    "concurrent_status_codes": codes,
    "timing_scope": "HTTP client through API, encoder, PostgreSQL and serialization",
    "cold_start_measured": False,
    "device": "RTX 3050 Laptop GPU",
    "limitation": "Single-user local run; not a sustained production load test",
}
(ROOT / "artifacts/reports/api-performance.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
