"""Frozen AI-authored diagnostic inputs; never a substitute for human validation."""

import csv
import hashlib
import json
from pathlib import Path

from setu.data import Dataset, load_dataset
from setu.encoders import ROOT
from setu.normalization import SPELLINGS
from setu.schemas import clean_text

CHALLENGE = ROOT / 'data/challenge'
PROTOCOL = {
    'version': 'setu-diagnostic-v1',
    'authorship': 'agent_authored',
    'human_reviewed': False,
    'selection_candidates': ['nandi-128', 'nandi-repair', 'nandi-fusion'],
    'selection_rule': 'development mean Recall@5; listed order breaks ties toward simplicity',
    'dimensions': [768, 512, 256, 128],
    'repair_spellings': SPELLINGS,
    'repair_version': 'conservative-units-v1',
    'rrf_constant': 60,
    'retrieval_depth': 10,
    'bootstrap_resamples': 1000,
    'seed': 42,
    'no_answer_policy': 'diagnostic retrieval only; excluded from relevance metrics',
}


def load_challenge(path: Path | None = None) -> list[dict]:
    return [json.loads(line) for line in (path or CHALLENGE / 'queries.jsonl')
            .read_text(encoding='utf-8').splitlines() if line.strip()]


def validate_challenge(rows: list[dict], data: Dataset) -> None:
    ids, texts, groups = set(), set(), {}
    docs = {d.id: d for d in data.documents}
    if not rows:
        raise ValueError('Empty challenge')
    for row in rows:
        if row['id'] in ids or not row['text'].strip():
            raise ValueError('Duplicate ID or blank query')
        canonical = clean_text(row['text']).casefold()
        if canonical in texts:
            raise ValueError('Duplicate query text')
        ids.add(row['id'])
        texts.add(canonical)
        if row['review_status'] != 'agent_authored' or row['provenance'] != 'AI-authored diagnostic':
            raise ValueError('Human review cannot be inferred from generated data')
        if row['split'] not in {'dev', 'test', 'diagnostic'}:
            raise ValueError('Unknown split')
        group = row['intent']
        if group in groups and groups[group] != row['split']:
            raise ValueError('An intent crosses development/test boundaries')
        groups[group] = row['split']
        positives = row['relevant_ids']
        if len(set(positives)) != len(positives) or any(p not in docs for p in positives):
            raise ValueError('Unknown or duplicate relevant document')
        if not positives and row['split'] != 'diagnostic':
            raise ValueError('No-answer cases must remain diagnostic')
        if positives and any(docs[p].template_group != group for p in positives):
            raise ValueError('Relevance must match the declared intent')
    if not {'dev', 'test'} <= set(groups.values()):
        raise ValueError('Development and test intents required')


def input_identity(rows: list[dict]) -> dict:
    def digest(value):
        return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True)
                              .encode('utf-8')).hexdigest()
    return {'queries_sha256': digest(rows), 'protocol_sha256': digest(PROTOCOL),
            'corpus_hash': load_dataset().corpus_hash}


def freeze_inputs(rows: list[dict], path: Path = CHALLENGE / 'freeze.json') -> dict:
    validate_challenge(rows, load_dataset())
    identity = input_identity(rows)
    with path.open('x', encoding='utf-8') as stream:
        json.dump({**identity, 'protocol': PROTOCOL}, stream, ensure_ascii=False, indent=2)
    return identity


def verify_freeze(rows: list[dict], path: Path = CHALLENGE / 'freeze.json') -> dict:
    frozen = json.loads(path.read_text(encoding='utf-8'))
    if any(frozen.get(k) != v for k, v in input_identity(rows).items()):
        raise ValueError('Inputs differ from the frozen challenge; create a new version')
    validate_challenge(rows, load_dataset())
    return frozen


def export_challenge_review(path: Path) -> None:
    rows = load_challenge()
    verify_freeze(rows)
    docs = {d.id: d for d in load_dataset().documents}
    fields = ['id', 'text', 'split', 'intent', 'relevant_ids', 'expected_passages',
              'human_confirmed', 'reviewer', 'notes']
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in ['id', 'text', 'split', 'intent']} | {
                'relevant_ids': ';'.join(row['relevant_ids']),
                'expected_passages': '\n\n'.join(docs[p].body for p in row['relevant_ids']),
                'human_confirmed': '', 'reviewer': '', 'notes': '',
            })
