"""Export deterministic observed failures, without inventing causal explanations."""

import json
from urllib.parse import quote

from setu.artifacts import load_index
from setu.dimensions import truncate_normalize
from setu.encoders import ROOT
from setu.external import CACHE, romanise
from setu.retrieval import dense_rank

report = json.loads((ROOT / "artifacts/reports/external.json").read_text())
rows = [
    json.loads(line)
    for line in (ROOT / "artifacts/reports/external-per-query.jsonl").read_text().splitlines()
]
documents = json.loads((CACHE / "candidate-documents.json").read_text(encoding="utf-8"))
topics = dict(
    line.split("\t", 1) for line in (CACHE / "topics.tsv").read_text(encoding="utf-8").splitlines()
)
docs, metadata = load_index(
    ROOT / "artifacts/indexes/miracl-nandi-documents", {"corpus_hash": report["content_hash"]}
)
queries, qmeta = load_index(
    ROOT / "artifacts/indexes/miracl-nandi-queries", {"corpus_hash": report["content_hash"]}
)
docs, queries = truncate_normalize(docs, 128), truncate_normalize(queries, 128)
positions = {id_: index for index, id_ in enumerate(qmeta["ids"])}
failures = sorted(
    [r for r in rows if r["method"] == "nandi-128" and r["recall@5"] == 0],
    key=lambda r: (r["query_id"], r["variant"]),
)[:10]
lines = [
    "# Observed retrieval failures",
    "",
    "First ten zero-Recall@5 Nandi-128 failures sorted by original query ID and variant.",
    "This is a deterministic diagnostic sample, not a representative population estimate.",
    "Expected/retrieved titles are observed; root causes require further controlled experiments.",
    "",
]
for row in failures:
    id_, variant = row["query_id"], row["variant"]
    text = topics[id_] if variant == "native_hindi" else romanise(topics[id_])
    index = positions[f"{id_}-{variant}"]
    ranking = dense_rank(queries[index], docs, metadata["ids"], 5)
    title = documents[ranking[0][0]]["title"]
    lines.extend(
        [
            f"## Query {id_}: {variant}",
            "",
            f"> {text}",
            "",
            f"Top retrieved article: [{title}](https://hi.wikipedia.org/wiki/{quote(title)}).",
            "Known relevant passages were absent from the top five.",
            "Next check: inspect lexical ambiguity, the transformation and truncation before attributing an error to the model.",
            "",
        ]
    )
lines.extend(
    [
        "## What the evidence supports",
        "",
        "Mechanical ITRANS is a large distribution shift and is not interchangeable with casual Hinglish.",
        "Vector truncation changes nearest-neighbour geometry; paired deltas quantify that change without proving a causal language mechanism.",
        "Native-query retrieval errors also remain, so script handling is not the only source of failure.",
        "",
        "Sources: MIRACL Hindi development topics and Wikipedia-derived passage titles; pinned revisions are in artifacts/reports/external.json.",
    ]
)
(ROOT / "docs/FAILURE_ANALYSIS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Exported {len(failures)} observed failures.")
