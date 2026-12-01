import pytest

from setu.challenge_study import paired_comparison, select_intervention, verify_selection


def test_selection_uses_development_only_and_simple_ties():
    summaries = {'nandi-128': {'recall@5': .5}, 'nandi-repair': {'recall@5': .5},
                 'nandi-fusion': {'recall@5': .4}}
    assert select_intervention(summaries) == 'nandi-128'
    summaries['nandi-fusion']['recall@5'] = .6
    assert select_intervention(summaries) == 'nandi-fusion'


def test_paired_transitions_align_query_ids_and_preserve_regressions():
    baseline = [{'query_id': 'a', 'group': 'x', 'recall@5': 1.0},
                {'query_id': 'b', 'group': 'y', 'recall@5': 0.0}]
    candidate = [{'query_id': 'b', 'group': 'y', 'recall@5': 1.0},
                 {'query_id': 'a', 'group': 'x', 'recall@5': 0.0}]
    result = paired_comparison(baseline, candidate)
    assert result['improved'] == result['regressed'] == 1
    assert result['interval']['mean'] == 0
    with pytest.raises(ValueError, match='paired'):
        paired_comparison(baseline, candidate[:1])


def test_test_requires_selection_bound_to_frozen_inputs():
    identity = {'queries_sha256': 'a', 'protocol_sha256': 'b', 'corpus_hash': 'c'}
    selection = {**identity, 'selected': 'nandi-128', 'selected_on': 'dev'}
    verify_selection(selection, identity)
    with pytest.raises(ValueError, match='selection'):
        verify_selection({**selection, 'queries_sha256': 'different'}, identity)
    with pytest.raises(ValueError, match='selection'):
        verify_selection({**selection, 'selected_on': 'test'}, identity)
