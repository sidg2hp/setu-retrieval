"""Actual temporary PostgreSQL relation sizes and cached-vector exact-query latency."""

import json
import platform
import time
import uuid
from pathlib import Path

import numpy as np
from sqlalchemy import text

from setu.challenge import load_challenge, verify_freeze
from setu.challenge_study import REPORTS, query_vectors, run_provenance, write_new
from setu.data import load_dataset
from setu.db import make_engine
from setu.dimensions import truncate_normalize
from setu.encoders import ROOT
from setu.ingestion import load_serving_index


def measure_dimensions(engine, documents: np.ndarray, queries: np.ndarray, ids: list[str],
                       dimensions: list[int], samples: int = 40) -> list[dict]:
    if (documents.ndim != 2 or queries.ndim != 2 or queries.shape[1] != documents.shape[1]
            or len(ids) != len(documents) or len(ids) != len(set(ids)) or not len(queries)
            or not dimensions or len(dimensions) != len(set(dimensions))
            or documents.shape[1] != 768
            or any(d not in {768, 512, 256, 128} for d in dimensions) or samples < 2):
        raise ValueError('Invalid dimension, shape, IDs or sample count')
    output = []
    with engine.begin() as connection:
        for dim in dimensions:
            vectors = truncate_normalize(documents, dim)
            qvectors = truncate_normalize(queries, dim)
            table = 'setu_measure_' + uuid.uuid4().hex
            connection.execute(text(f'CREATE TEMP TABLE {table} '
                                    f'(id text PRIMARY KEY, embedding vector({dim}) NOT NULL) '
                                    'ON COMMIT DROP'))
            connection.execute(text(f'INSERT INTO {table} (id, embedding) '
                                    'VALUES (:id, CAST(:embedding AS vector))'),
                               [{'id': id_, 'embedding': json.dumps(v.tolist())}
                                for id_, v in zip(ids, vectors, strict=True)])
            connection.execute(text(f'ANALYZE {table}'))
            sizes = connection.execute(text(
                'SELECT pg_relation_size(CAST(:name AS regclass)) AS heap, '
                'pg_table_size(CAST(:name AS regclass)) AS table_bytes, '
                'pg_indexes_size(CAST(:name AS regclass)) AS index_bytes, '
                'pg_total_relation_size(CAST(:name AS regclass)) AS total'),
                {'name': 'pg_temp.' + table}).mappings().one()
            sql = text(f'SELECT id FROM {table} ORDER BY embedding <=> CAST(:query AS vector), '
                       'id LIMIT 5')
            # Encode and serialize outside timing; only SQL execution and result transfer are timed.
            payloads = [{'query': json.dumps(v.tolist())} for v in qvectors]
            for payload in payloads[:3]:
                connection.execute(sql, payload).all()
            timings = []
            for i in range(samples):
                started = time.perf_counter()
                connection.execute(sql, payloads[i % len(payloads)]).all()
                timings.append((time.perf_counter() - started) * 1000)
            output.append({'dimension': dim, 'documents': len(ids),
                           'raw_vector_bytes': vectors.nbytes,
                           'heap_bytes': sizes['heap'], 'table_bytes': sizes['table_bytes'],
                           'primary_index_bytes': sizes['index_bytes'],
                           'total_relation_bytes': sizes['total'], 'samples': samples,
                           'distinct_query_vectors': min(samples, len(qvectors)),
                           'sql_p50_ms': float(np.median(timings)),
                           'sql_p95_ms': float(np.quantile(timings, .95))})
    return output


def run_efficiency(output: Path = REPORTS / 'efficiency.json') -> dict:
    if output.exists():
        raise FileExistsError('Preserve measured evidence; choose a new output file')
    rows = load_challenge()
    frozen = verify_freeze(rows)
    data = load_dataset()
    documents, _ = load_serving_index(ROOT / 'artifacts/indexes/nandi-documents', data, 'nandi')
    texts = [r['text'] for r in rows if r['split'] == 'dev']
    started = time.perf_counter()
    queries = query_vectors('nandi', texts)
    preparation = (time.perf_counter() - started) * 1000
    engine = make_engine()
    try:
        with engine.connect() as connection:
            server = connection.execute(text('SELECT version()')).scalar_one()
            pgvector = connection.execute(text("SELECT extversion FROM pg_extension "
                                               "WHERE extname = 'vector'")).scalar_one()
        result = measure_dimensions(engine, documents, queries, [d.id for d in data.documents],
                                    [768, 512, 256, 128], samples=40)
    finally:
        engine.dispose()
    report = {**run_provenance(), 'corpus_hash': data.corpus_hash,
              'queries_sha256': frozen['queries_sha256'],
              'results': result, 'postgresql': server, 'pgvector': pgvector,
              'client_platform': platform.platform(), 'query_cache_load_or_encode_ms': preparation,
              'timing_scope': 'Warm exact PostgreSQL SELECT plus local client result transfer; '
                              'encoding and JSON serialization excluded',
              'storage_scope': 'Temporary tables with text primary key and vector; table_bytes '
                               'includes heap/TOAST/auxiliary forks; total includes primary index',
              'limitations': ['160 fictional passages; fixed overhead dominates small relations.',
                              'No ANN index. This is not a full application database-size comparison.',
                              'No encoder or end-to-end speedup is established. Query vectors are cached.',
                              '40 warm samples per dimension on one local PostgreSQL container; '
                              'not a sustained load benchmark.']}
    write_new(output, report)
    return report
