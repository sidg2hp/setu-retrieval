"""Exercise the actual CPU image through its same-origin gateway."""

import json
import time

import httpx

from setu.encoders import ROOT

base = "http://127.0.0.1:8080"
started = time.perf_counter()
with httpx.Client(timeout=240) as client:
    html = client.get(base)
    html.raise_for_status()
    assert "Setu" in html.text
    readiness = client.get(f"{base}/health/ready")
    readiness.raise_for_status()
    response = client.post(
        f"{base}/api/v1/search",
        json={"query": "Tara: मेरा रिफंड कब आएगा?", "method": "nandi", "top_k": 5},
    )
    response.raise_for_status()
    result = response.json()
    assert result["hits"][0]["id"] == "refund_time-tara", result
    assert result["processing_mode"] == "hosted"
    assert "default-src 'self'" in response.headers["content-security-policy"]
report = {
    "image": "setu:local",
    "gateway": base,
    "status": "passed",
    "device": "cpu",
    "processing_mode": result["processing_mode"],
    "source_id": result["hits"][0]["id"],
    "first_request_including_load_ms": result["elapsed_ms"],
    "verification_wall_seconds": time.perf_counter() - started,
    "checks": [
        "static frontend",
        "readiness",
        "Hindi inference",
        "PostgreSQL retrieval",
        "same-origin gateway",
        "content security policy",
    ],
}
(ROOT / "artifacts/reports/container-verification.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
