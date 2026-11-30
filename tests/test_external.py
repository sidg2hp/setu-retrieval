from setu.external import read_qrels, romanise


def test_qrels_preserves_multiple_positives_and_native_query_is_transliterated(tmp_path):
    file = tmp_path / "qrels.tsv"
    file.write_text("q1\tQ0\td1\t1\nq1\tQ0\td2\t0\nq1\tQ0\td3\t1\n")
    positive, pool = read_qrels(file)
    assert positive == {"q1": {"d1", "d3"}}
    assert pool == {"d1", "d2", "d3"}
    assert romanise("भारत") != "भारत"
    assert romanise("भारत") == romanise("भारत")
