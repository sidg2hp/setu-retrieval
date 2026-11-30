"""Ingest only verified corpus-bound artifacts; never activate an incomplete index."""

import json

from setu.artifacts import load_index
from setu.data import load_dataset
from setu.db import make_engine
from setu.dimensions import truncate_normalize
from setu.encoders import MODEL_CONFIG, ROOT
from setu.store import Store

data = load_dataset()
store = Store(make_engine())
store.ingest(data)
for name in ["e5", "nandi"]:
    config = MODEL_CONFIG[name]
    vectors, metadata = load_index(
        ROOT / f"artifacts/indexes/{name}-documents",
        {
            "corpus_hash": data.corpus_hash,
            "revision": config["revision"],
            "dimension": config["dimension"],
            "ids": [d.id for d in data.documents],
        },
    )
    dimension = 128 if name == "nandi" else 384
    if name == "nandi":
        vectors = truncate_normalize(vectors, dimension)
    model_id = f"{name}-{config['revision'][:12]}-{dimension}-l2"
    store.add_model(model_id, name, config["revision"], dimension)
    store.ingest_embeddings(model_id, data.corpus_hash, metadata["ids"], vectors)
    store.activate(model_id, data.corpus_hash)
for name in ["dev", "test", "external", "training"]:
    file = ROOT / f"artifacts/reports/{name}.json"
    if file.exists():
        store.save_evaluation(name, json.loads(file.read_text(encoding="utf-8")))
print(json.dumps({"active": store.active(), "documents": len(data.documents)}))
