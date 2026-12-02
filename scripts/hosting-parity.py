"""Freeze lexical parity examples against the unchanged Python reference."""
import json
from pathlib import Path

from setu.data import load_dataset
from setu.retrieval import LexicalIndex

root = Path(__file__).resolve().parents[1]
data = load_dataset()
documents = sorted(data.documents, key=lambda d: d.id)
index = LexicalIndex([d.body for d in documents], [d.id for d in documents])
queries = [
    "Tara: मेरा रिफंड कब आएगा?",
    "Tara: mera refund kab aayega?",
    "Neer: dispatch ke baad shipping address change hoga?",
    "refund refund working days",
    "zzzzunmatchedtoken",
    "Tara: password reset link",
]
rows = [{"query": q, "ranking": index.search(q, 5)} for q in queries]
(root / "hosting/parity.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Frozen {len(rows)} Python BM25 reference rankings.")
