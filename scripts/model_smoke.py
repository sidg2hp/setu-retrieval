"""Run an actual pinned encoder against a Hindi query and two English passages."""

import json
import sys
import time
from pathlib import Path

from setu.encoders import Encoder

name = sys.argv[1] if len(sys.argv) > 1 else "e5"
started = time.perf_counter()
encoder = Encoder(name)
documents = encoder.encode(
    [
        "A refund arrives in your bank account within five working days.",
        "Change your account password in the security settings.",
    ],
    "document",
)
query = encoder.encode(["मेरा रिफंड कब आएगा?"], "query")
scores = (query @ documents.T)[0]
assert int(scores.argmax()) == 0, scores
report = {
    "model": name,
    "revision": encoder.config["revision"],
    "device": encoder.device,
    "scores": scores.tolist(),
    "dimension": int(query.shape[1]),
    "elapsed_s": time.perf_counter() - started,
    "nearest_document": "refund",
    "verified": True,
}
output = Path("artifacts/reports")
output.mkdir(parents=True, exist_ok=True)
(output / f"smoke-{name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
