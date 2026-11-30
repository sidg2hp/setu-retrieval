"""Materialize original fictional policy templates; never implies human review."""

import csv
import json
import re
from collections import Counter
from pathlib import Path

from setu.schemas import Document, Query
from setu.splits import split_family

root = Path("data")
rows = list(csv.DictReader((root / "policy_templates.psv").open(encoding="utf-8"), delimiter="|"))
brands = ["Tara", "Neer", "Asha", "Veda"]
documents = []
queries = {kind: [] for kind in ["english", "hindi", "romanised", "hinglish", "noisy"]}
noise = {"kab": "kb", "kaise": "kese", "kitne": "ktne", "karu": "kru", "hai": "h"}
for row in rows:
    for brand in brands:
        family = f"{row['key']}-{brand.lower()}"
        doc = Document(
            id=family,
            family_id=family,
            title=f"{brand}: {row['title']}",
            body=f"{brand} policy. {row['english_policy']} {row['hindi_policy']}",
            domain=row["domain"],
            template_group=row["key"],
        )
        documents.append(doc)
        for variant in queries:
            text = row["hinglish_query"] if variant == "noisy" else row[f"{variant}_query"]
            if variant == "noisy":
                text = re.sub(r"\b\w+\b", lambda m: noise.get(m[0].lower(), m[0]), text)
            queries[variant].append(
                Query(
                    id=f"{family}-{variant}",
                    family_id=family,
                    text=f"{brand}: {text}",
                    variant=variant,
                    split=split_family(row["key"]),
                    relevant_ids=[doc.id],
                    provenance="original template + fictional brand; bounded token noise"
                    if variant == "noisy"
                    else "original agent-authored bilingual template + fictional brand",
                )
            )


def write_rows(name, values):
    (root / name).write_text(
        "\n".join(v.model_dump_json() for v in values) + "\n", encoding="utf-8"
    )


write_rows("documents.jsonl", documents)
for variant, values in queries.items():
    write_rows(f"queries-{variant}.jsonl", values)
manifest = {
    "schema_version": 1,
    "documents": len(documents),
    "queries": 800,
    "template_groups": len(rows),
    "synthetic": True,
    "human_reviewed": False,
    "warning": "Repeated brand templates; controlled synthetic domain study only",
    "query_splits": dict(Counter(q.split for values in queries.values() for q in values)),
}
(root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest))
