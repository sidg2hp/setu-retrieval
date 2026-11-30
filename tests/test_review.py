import csv

import pytest

from setu.data import load_dataset
from setu.review import export_review, import_review


def test_review_requires_exact_ids_and_explicit_human_confirmation(tmp_path):
    queries = load_dataset().queries[:2]
    file = tmp_path / "review.csv"
    export_review(queries, file)
    with pytest.raises(ValueError, match="confirmation"):
        import_review(queries, file)
    rows = list(csv.DictReader(file.open(encoding="utf-8-sig")))
    for row in rows:
        row["human_confirmed"] = "yes"
    with file.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    assert all(q.review_status == "human_reviewed" for q in import_review(queries, file))
    with pytest.raises(ValueError, match="IDs"):
        import_review(queries[:1], file)
