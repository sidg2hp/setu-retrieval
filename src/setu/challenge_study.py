"""Development-selected diagnostic intervention, separate from published v0.1 evidence."""

import json
import platform
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from setu.artifacts import load_index, save_index
from setu.challenge import PROTOCOL, load_challenge, verify_freeze
from setu.data import load_dataset
from setu.dimensions import truncate_normalize
from setu.encoders import MODEL_CONFIG, ROOT, Encoder
from setu.ingestion import load_serving_index, prepared_text_hash
from setu.metrics import score_ranking
from setu.normalization import normalize_query
from setu.retrieval import LexicalIndex, dense_rank, fuse_rankings
from setu.statistics import grouped_interval

REPORTS = ROOT / 'artifacts/reports/v02'


def run_provenance() -> dict:
    return {'git_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip(),
            'source_tree_dirty': subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'src',
                                                  'configs'], cwd=ROOT).returncode != 0,
            'recorded_at_utc': datetime.now(UTC).isoformat(),
            'python': platform.python_version(), 'numpy': np.__version__}


def write_new(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def select_intervention(summaries: dict) -> str:
    return max(PROTOCOL['selection_candidates'], key=lambda m: summaries[m]['recall@5'])


def verify_selection(selection: dict, identity: dict) -> None:
    if (selection.get('selected_on') != 'dev'
            or selection.get('selected') not in PROTOCOL['selection_candidates']
            or any(selection.get(k) != identity[k] for k in
                   ['queries_sha256', 'protocol_sha256', 'corpus_hash'])):
        raise ValueError('Invalid development selection for frozen inputs')


def paired_comparison(baseline: list[dict], candidate: list[dict]) -> dict:
    left = {r['query_id']: r for r in baseline}
    right = {r['query_id']: r for r in candidate}
    if (not left or set(left) != set(right) or len(left) != len(baseline)
            or len(right) != len(candidate)
            or any(left[q]['group'] != right[q]['group'] for q in left)):
        raise ValueError('Mismatched paired query IDs or groups')
    deltas = [(left[q]['group'], right[q]['recall@5'] - left[q]['recall@5']) for q in left]
    return {'interval': grouped_interval(deltas),
            'improved': sum(d > 0 for _, d in deltas),
            'regressed': sum(d < 0 for _, d in deltas),
            'tied': sum(d == 0 for _, d in deltas), 'queries': len(deltas)}


def query_vectors(model: str, texts: list[str]) -> np.ndarray:
    config = MODEL_CONFIG[model]
    identity = prepared_text_hash(texts, model, 'query')
    path = ROOT / f'artifacts/indexes/v02/{model}-{identity}'
    metadata = {'model': model, **config, 'ids': [str(i) for i in range(len(texts))],
                'prepared_text_hash': identity, 'normalization': 'l2'}
    try:
        return load_index(path, metadata)[0]
    except FileNotFoundError:
        encoder = Encoder(model)
        try:
            vectors = encoder.encode(texts, 'query')
            save_index(path, vectors, metadata)
            return vectors
        finally:
            encoder.close()


def summarize(rows: list[dict]) -> dict:
    by_variant = {}
    for variant in sorted({r['variant'] for r in rows}):
        selected = [r for r in rows if r['variant'] == variant]
        by_variant[variant] = {'queries': len(selected),
                               'recall@5': float(np.mean([r['recall@5'] for r in selected]))}
    return {'queries': len(rows),
            **{metric: float(np.mean([r[metric] for r in rows]))
               for metric in ['recall@5', 'mrr@10', 'ndcg@10']},
            'interval': grouped_interval([(r['group'], r['recall@5']) for r in rows]),
            'variants': by_variant}


def run_challenge(split: str, output: Path = REPORTS) -> dict:
    if split not in {'dev', 'test'}:
        raise ValueError('Explicit dev or test split required')
    all_queries = load_challenge()
    frozen = verify_freeze(all_queries)
    identity = {k: frozen[k] for k in ['queries_sha256', 'protocol_sha256', 'corpus_hash']}
    destination = output / f'challenge-{split}.json'
    if destination.exists():
        raise FileExistsError('Preserve existing evidence; use a new output directory to reproduce')
    selection_path = output / 'selection.json'
    if split == 'test':
        selection = json.loads(selection_path.read_text(encoding='utf-8'))
        verify_selection(selection, identity)
        development = json.loads((output / 'challenge-dev.json').read_text(encoding='utf-8'))
        if select_intervention(development['summary']) != selection['selected']:
            raise ValueError('Development summary differs from frozen selection')
    data = load_dataset()
    docs = data.documents
    ids = [d.id for d in docs]
    queries = [q for q in all_queries if q['split'] == split
               or (split == 'test' and q['split'] == 'diagnostic')]
    lexical = LexicalIndex([d.body for d in docs], ids)
    rankings = {'bm25': [lexical.search(q['text'], 10) for q in queries]}
    for model in ['e5', 'nandi']:
        documents, _ = load_serving_index(ROOT / f'artifacts/indexes/{model}-documents', data, model)
        texts = [q['text'] for q in queries]
        original = query_vectors(model, texts)
        dimensions = PROTOCOL['dimensions'] if model == 'nandi' else [384]
        for dim in dimensions:
            dv = truncate_normalize(documents, dim) if model == 'nandi' else documents
            qv = truncate_normalize(original, dim) if model == 'nandi' else original
            method = f'{model}-{dim}'
            rankings[method] = [dense_rank(v, dv, ids, 10) for v in qv]
        if model == 'nandi':
            repaired = truncate_normalize(query_vectors(model, [normalize_query(t) for t in texts]), 128)
            dv = truncate_normalize(documents, 128)
            rankings['nandi-repair'] = [dense_rank(v, dv, ids, 10) for v in repaired]
            rankings['nandi-fusion'] = [fuse_rankings([a, b], 10, constant=60) for a, b in
                                         zip(rankings['nandi-128'], rankings['nandi-repair'], strict=True)]
    rows = []
    for method, results in rankings.items():
        for query, ranking in zip(queries, results, strict=True):
            metrics = score_ranking([p for p, _ in ranking], set(query['relevant_ids'])) \
                if query['relevant_ids'] else {}
            rows.append({'method': method, 'query_id': query['id'], 'group': query['intent'],
                         'variant': query['variant'], 'split': query['split'], **metrics,
                         'ranking': [{'id': p, 'score': s} for p, s in ranking]})
    scored = [r for r in rows if r['split'] != 'diagnostic']
    summary = {m: summarize([r for r in scored if r['method'] == m]) for m in rankings}
    baseline = [r for r in scored if r['method'] == 'nandi-128']
    comparisons = {m: paired_comparison(baseline, [r for r in scored if r['method'] == m])
                   for m in rankings if m != 'nandi-128'}
    report = {**identity, 'split': split, 'human_reviewed': False, 'summary': summary,
              'paired_vs_nandi128': comparisons, 'rows': rows,
              **run_provenance(),
              'models': MODEL_CONFIG, 'platform': platform.platform(), 'protocol': PROTOCOL}
    write_new(destination, report)
    if split == 'dev':
        write_new(selection_path, {**identity, 'selected': select_intervention(summary),
                                  'selected_on': 'dev', 'rule': PROTOCOL['selection_rule']})
    else:
        write_new(output / 'challenge.json', {
            **identity, 'human_reviewed': False, 'selection': selection,
            'queries': all_queries, 'documents': [d.model_dump() for d in docs],
            'development': {k: v for k, v in development.items() if k != 'rows'},
            'test': {k: v for k, v in report.items() if k != 'rows'},
            'rows': development['rows'] + rows,
            'limitations': [
                'AI-authored casual-style diagnostics, not natural human-query evidence. Human review pending.',
                'Small known fictional policy corpus; ten intent groups per split. Prior experiments used these intents.',
                'Selection uses development only. Other test comparisons are predeclared secondary diagnostics.',
                'No-answer cases are excluded from Recall@5; no abstention or confidence calibration is implemented.',
                'Relevance and multiple brand-equivalent positives require independent human validation.',
            ],
        })
    return {'split': split, 'summary': summary, 'paired_vs_nandi128': comparisons}
