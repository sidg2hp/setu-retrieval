"""Paired compression deltas on identical original MIRACL query IDs."""

import json

from setu.encoders import ROOT
from setu.statistics import grouped_interval

rows = [
    json.loads(line)
    for line in (ROOT / "artifacts/reports/external-per-query.jsonl").read_text().splitlines()
]
result = {}
for variant in ["native_hindi", "itrans_romanised"]:
    baseline = {
        r["query_id"]: r["recall@5"]
        for r in rows
        if r["method"] == "nandi-768" and r["variant"] == variant
    }
    result[variant] = {}
    for dimension in [512, 256, 128]:
        candidate = {
            r["query_id"]: r["recall@5"]
            for r in rows
            if r["method"] == f"nandi-{dimension}" and r["variant"] == variant
        }
        result[variant][str(dimension)] = grouped_interval(
            [(id_, candidate[id_] - baseline[id_]) for id_ in sorted(baseline)]
        )
report = {
    "metric": "Recall@5",
    "delta": "shorter minus 768d, paired by original query",
    "results": result,
    "raw_vector_storage_reduction_128": 1 - 128 / 768,
    "limitation": "Exploratory small-sample analysis; no broad equivalence claim",
}
(ROOT / "artifacts/reports/compression-paired.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
