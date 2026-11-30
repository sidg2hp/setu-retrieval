"""Record actual hardware and bounded encoder timings, without inferred claims."""

import json
import platform
import statistics
import time
from pathlib import Path

import torch

from setu.encoders import Encoder

report = {
    "platform": platform.platform(),
    "python": platform.python_version(),
    "torch": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
}
if torch.cuda.is_available():
    report.update(
        device=torch.cuda.get_device_name(0),
        total_vram_mb=torch.cuda.get_device_properties(0).total_memory / 2**20,
        cuda_runtime=torch.version.cuda,
    )
encoder = Encoder("e5")
encoder.encode(["मेरा रिफंड कब आएगा?"], "query")
timings = []
for _ in range(20):
    start = time.perf_counter()
    encoder.encode(["मेरा रिफंड कब आएगा?"], "query")
    timings.append((time.perf_counter() - start) * 1000)
report.update(
    device_used=encoder.device,
    warm_samples=len(timings),
    warm_p50_ms=statistics.median(timings),
    warm_p95_ms=sorted(timings)[18],
)
if torch.cuda.is_available():
    report.update(
        peak_allocated_mb=torch.cuda.max_memory_allocated() / 2**20,
        peak_reserved_mb=torch.cuda.max_memory_reserved() / 2**20,
    )
Path("artifacts/reports/hardware.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
