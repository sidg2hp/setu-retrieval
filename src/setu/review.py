"""Explicit human review import: never auto-certify generated examples."""

import csv
from pathlib import Path

from setu.schemas import Query


def export_review(queries: list[Query], file: Path) -> None:
    with file.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=["id", "text", "variant", "relevant_ids", "human_confirmed", "notes"]
        )
        writer.writeheader()
        writer.writerows(
            {
                "id": q.id,
                "text": q.text,
                "variant": q.variant,
                "relevant_ids": ";".join(q.relevant_ids),
                "human_confirmed": "",
                "notes": "",
            }
            for q in queries
        )


def import_review(queries: list[Query], file: Path) -> list[Query]:
    with file.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {q.id: q for q in queries}
    if len(rows) != len(expected) or {r["id"] for r in rows} != set(expected):
        raise ValueError("Review IDs must match exactly without duplicates")
    reviewed = []
    for row in rows:
        query = expected[row["id"]]
        if row["text"] != query.text or row["relevant_ids"] != ";".join(query.relevant_ids):
            raise ValueError("Changed examples need explicit dataset revision before review")
        if row["human_confirmed"].strip().lower() != "yes":
            raise ValueError("Explicit human confirmation is required for every example")
        reviewed.append(query.model_copy(update={"review_status": "human_reviewed"}))
    return reviewed
