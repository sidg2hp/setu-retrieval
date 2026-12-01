"""Check frozen identities and recompute reported metrics from committed rankings."""

import json
import math

from setu.challenge import load_challenge, verify_freeze
from setu.challenge_study import REPORTS, paired_comparison, select_intervention, summarize
from setu.data import load_dataset
from setu.encoders import MODEL_CONFIG
from setu.metrics import score_ranking

queries = load_challenge()
frozen = verify_freeze(queries)
report = json.loads((REPORTS / 'challenge.json').read_text(encoding='utf-8'))
assert report['queries'] == queries
assert report['documents'] == [d.model_dump() for d in load_dataset().documents]
assert report['human_reviewed'] is False
for key in ['queries_sha256', 'protocol_sha256', 'corpus_hash']:
    assert report[key] == frozen[key] == report['selection'][key]
assert report['selection']['selected_on'] == 'dev'
assert report['selection']['selected'] == select_intervention(report['development']['summary'])
expected_methods = {'bm25', 'e5-384', 'nandi-768', 'nandi-512', 'nandi-256', 'nandi-128',
                    'nandi-repair', 'nandi-fusion'}
by_query = {q['id']: q for q in queries}
documents = {d['id'] for d in report['documents']}
seen = set()
for row in report['rows']:
    key = row['query_id'], row['method']
    assert key not in seen
    seen.add(key)
    query = by_query[row['query_id']]
    assert row['group'] == query['intent'] and row['split'] == query['split']
    ranking = row['ranking']
    assert len(ranking) == 10 and len({r['id'] for r in ranking}) == 10
    assert all(r['id'] in documents and math.isfinite(r['score']) for r in ranking)
    if query['relevant_ids']:
        expected = score_ranking([r['id'] for r in ranking], set(query['relevant_ids']))
        assert all(abs(row[k] - value) < 1e-12 for k, value in expected.items())
    else:
        assert 'recall@5' not in row and query['split'] == 'diagnostic'
assert seen == {(q['id'], method) for q in queries for method in expected_methods}
for split, name in [('dev', 'development'), ('test', 'test')]:
    part = report[name]
    assert part['models'] == MODEL_CONFIG
    assert part['source_tree_dirty'] is False
    rows = [r for r in report['rows'] if r['split'] == split]
    for method in expected_methods:
        actual = [r for r in rows if r['method'] == method]
        assert summarize(actual) == part['summary'][method]
        if method != 'nandi-128':
            assert paired_comparison([r for r in rows if r['method'] == 'nandi-128'], actual) \
                == part['paired_vs_nandi128'][method]
    original = json.loads((REPORTS / f'challenge-{split}.json').read_text(encoding='utf-8'))
    assert original['rows'] == [r for r in report['rows'] if r['split'] == split or
                                (split == 'test' and r['split'] == 'diagnostic')]
    assert original['summary'] == part['summary']
print(f'Verified {len(queries)} diagnostic inputs and {len(seen)} measured query/method pairs.')
