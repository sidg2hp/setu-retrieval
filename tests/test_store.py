import os

import numpy as np
import pytest
from sqlalchemy import create_engine, text

from setu.data import load_dataset
from setu.store import Store

pytestmark = pytest.mark.integration


@pytest.fixture
def store():
    url = os.environ.get("SETU_TEST_DATABASE_URL")
    if not url:
        pytest.skip("SETU_TEST_DATABASE_URL is required for database integration")
    # Each test owns an isolated PostgreSQL schema, never deletes application data.
    import uuid

    schema = "test_" + uuid.uuid4().hex
    admin = create_engine(url)
    with admin.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    engine = create_engine(
        url,
        connect_args={"options": f"-csearch_path={schema},public"},
        execution_options={"schema_translate_map": {None: schema}},
    )
    instance = Store(engine)
    instance.initialize()
    yield instance
    engine.dispose()
    with admin.begin() as connection:
        connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
    admin.dispose()


def test_ingestion_is_idempotent_and_incomplete_index_cannot_activate(store):
    data = load_dataset()
    store.ingest(data)
    store.ingest(data)
    assert len(store.documents(data.corpus_hash)) == 160
    store.add_model("fixture", "fixture", "abc", 2)
    with pytest.raises(ValueError, match="incomplete"):
        store.activate("fixture", data.corpus_hash)


def test_database_cosine_ranking_and_dimension_validation(store):
    data = load_dataset()
    store.ingest(data)
    store.add_model("fixture", "fixture", "abc", 2)
    vectors = np.tile([0.0, 1.0], (160, 1)).astype(np.float32)
    vectors[0] = [1.0, 0.0]
    store.ingest_embeddings("fixture", data.corpus_hash, [d.id for d in data.documents], vectors)
    store.activate("fixture", data.corpus_hash)
    hits = store.dense_search("fixture", data.corpus_hash, [1.0, 0.0], 1)
    assert hits[0][0] == data.documents[0].id
    with pytest.raises(ValueError, match="dimension"):
        store.dense_search("fixture", data.corpus_hash, [1.0, 0.0, 0.0], 1)


def test_database_itself_rejects_missing_embedding(store):
    from sqlalchemy import insert
    from sqlalchemy.exc import IntegrityError

    from setu.db import EmbeddingRow

    data = load_dataset()
    store.ingest(data)
    store.add_model("fixture", "fixture", "abc", 2)
    with pytest.raises(IntegrityError):
        with store.engine.begin() as connection:
            connection.execute(
                insert(EmbeddingRow).values(
                    document_id=data.documents[0].id,
                    corpus_id=data.corpus_hash,
                    model_id="fixture",
                    dimension=2,
                    embedding=None,
                )
            )


def test_bm25_comparison_uses_explicit_primary_corpus_after_partial_rollback(store):
    from setu.schemas import SearchRequest
    from setu.service import SearchService

    original = load_dataset()
    changed_docs = list(original.documents)
    changed_docs[0] = changed_docs[0].model_copy(update={"body": "rollback-specific passage"})
    changed = original.model_copy(update={"documents": changed_docs})
    vectors = np.tile([1.0, 0.0], (160, 1)).astype(np.float32)
    for name, data in [("e5", original), ("nandi", changed)]:
        store.ingest(data)
        store.add_model(name, name, "fixture", 2)
        store.ingest_embeddings(name, data.corpus_hash, [d.id for d in data.documents], vectors)
        store.activate(name, data.corpus_hash)
    response = SearchService(store).search(
        SearchRequest(query="rollback-specific", method="bm25", corpus_version=changed.corpus_hash)
    )
    assert response.corpus_version == changed.corpus_hash
    assert response.hits[0].body == "rollback-specific passage"
