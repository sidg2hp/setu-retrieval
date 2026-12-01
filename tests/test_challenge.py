import copy

import pytest

from setu.challenge import freeze_inputs, load_challenge, validate_challenge, verify_freeze
from setu.data import load_dataset


def test_challenge_is_disjoint_explicitly_generated_and_has_multiple_positives():
    rows = load_challenge()
    validate_challenge(rows, load_dataset())
    assert len([q for q in rows if q['split'] != 'diagnostic']) == 80
    assert any(len(q['relevant_ids']) > 1 for q in rows)
    assert any(not q['relevant_ids'] and q['split'] == 'diagnostic' for q in rows)
    assert all(q['review_status'] == 'agent_authored' for q in rows)


def test_challenge_rejects_intent_leakage_and_fake_human_review():
    rows = load_challenge()
    leaked = copy.deepcopy(rows)
    leaked[0]['split'] = 'test' if leaked[0]['split'] == 'dev' else 'dev'
    with pytest.raises(ValueError, match='intent'):
        validate_challenge(leaked, load_dataset())
    dishonest = copy.deepcopy(rows)
    dishonest[0]['review_status'] = 'human_reviewed'
    with pytest.raises(ValueError, match='review'):
        validate_challenge(dishonest, load_dataset())


def test_freeze_rejects_changed_query_and_never_overwrites(tmp_path):
    rows = load_challenge()
    file = tmp_path / 'freeze.json'
    freeze_inputs(rows, file)
    verify_freeze(rows, file)
    changed = copy.deepcopy(rows)
    changed[0]['text'] += ' changed'
    with pytest.raises(ValueError, match='frozen'):
        verify_freeze(changed, file)
    with pytest.raises(FileExistsError):
        freeze_inputs(changed, file)
