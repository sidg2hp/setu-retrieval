"""Transactional corpus/index persistence; a partial index can never become active."""

import numpy as np
from sqlalchemy import delete, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from setu.data import Dataset, validate_dataset
from setu.db import ActiveRow, Base, CorpusRow, DocumentRow, EmbeddingRow, EvaluationRow, ModelRow


class Store:
    def __init__(self, engine):
        self.engine = engine

    def initialize(self):
        with self.engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            Base.metadata.create_all(connection)

    def ingest(self, data: Dataset):
        validate_dataset(data)
        corpus = data.corpus_hash
        with self.engine.begin() as connection:
            connection.execute(insert(CorpusRow).values(id=corpus).on_conflict_do_nothing())
            connection.execute(
                insert(DocumentRow)
                .values(
                    [
                        {
                            "id": d.id,
                            "corpus_id": corpus,
                            "family_id": d.family_id,
                            "title": d.title,
                            "body": d.body,
                            "domain": d.domain,
                            "source_label": d.source_label,
                        }
                        for d in data.documents
                    ]
                )
                .on_conflict_do_nothing()
            )

    def documents(self, corpus: str) -> list[dict]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(DocumentRow).where(DocumentRow.corpus_id == corpus).order_by(DocumentRow.id)
            ).all()
            return [
                {
                    key: getattr(row, key)
                    for key in ["id", "family_id", "title", "body", "domain", "source_label"]
                }
                for row in rows
            ]

    def add_model(self, id_: str, name: str, revision: str, dimension: int):
        with self.engine.begin() as connection:
            statement = (
                insert(ModelRow)
                .values(id=id_, name=name, revision=revision, dimension=dimension)
                .on_conflict_do_nothing()
            )
            connection.execute(statement)
            row = (
                connection.execute(select(ModelRow.__table__).where(ModelRow.id == id_))
                .mappings()
                .one()
            )
            if (row["name"], row["revision"], row["dimension"]) != (name, revision, dimension):
                raise ValueError("Immutable model metadata mismatch")

    def ingest_embeddings(self, model_id: str, corpus: str, ids: list[str], vectors: np.ndarray):
        with Session(self.engine) as session, session.begin():
            model = session.get(ModelRow, model_id)
            if (
                model is None
                or vectors.shape != (len(ids), model.dimension)
                or not np.isfinite(vectors).all()
                or len(set(ids)) != len(ids)
                or np.any(np.linalg.norm(vectors, axis=1) == 0)
            ):
                raise ValueError("Embedding dimension/model/IDs mismatch")
            if set(ids) != {d["id"] for d in self.documents(corpus)}:
                raise ValueError("Embedding IDs must cover exactly the corpus")
            # Replace one entire version transactionally; readers see old or new, never half.
            session.execute(
                delete(EmbeddingRow).where(
                    EmbeddingRow.model_id == model_id, EmbeddingRow.corpus_id == corpus
                )
            )
            session.add_all(
                [
                    EmbeddingRow(
                        document_id=id_,
                        corpus_id=corpus,
                        model_id=model_id,
                        dimension=model.dimension,
                        embedding=vector.tolist(),
                    )
                    for id_, vector in zip(ids, vectors, strict=True)
                ]
            )

    def activate(self, model_id: str, corpus: str):
        with Session(self.engine) as session, session.begin():
            model = session.get(ModelRow, model_id)
            count = session.scalar(
                select(func.count())
                .select_from(EmbeddingRow)
                .where(EmbeddingRow.model_id == model_id, EmbeddingRow.corpus_id == corpus)
            )
            documents = session.scalar(
                select(func.count()).select_from(DocumentRow).where(DocumentRow.corpus_id == corpus)
            )
            if model is None or not documents or count != documents:
                raise ValueError("Cannot activate incomplete index")
            session.execute(
                insert(ActiveRow)
                .values(name=model.name, model_id=model_id, corpus_id=corpus)
                .on_conflict_do_update(
                    index_elements=[ActiveRow.name],
                    set_={"model_id": model_id, "corpus_id": corpus},
                )
            )

    def active(self) -> dict[str, dict]:
        with Session(self.engine) as session:
            pairs = session.execute(
                select(ActiveRow, ModelRow).join(ModelRow, ActiveRow.model_id == ModelRow.id)
            ).all()
            return {
                active.name: {
                    "model_id": model.id,
                    "corpus_id": active.corpus_id,
                    "revision": model.revision,
                    "dimension": model.dimension,
                }
                for active, model in pairs
            }

    def dense_search(self, model_id: str, corpus: str, query: list[float], k: int):
        with Session(self.engine) as session:
            model = session.get(ModelRow, model_id)
            vector = np.asarray(query, dtype=np.float32)
            if (
                model is None
                or vector.shape != (model.dimension,)
                or not np.isfinite(vector).all()
                or np.linalg.norm(vector) == 0
            ):
                raise ValueError("Query dimension/model mismatch")
            distance = EmbeddingRow.embedding.cosine_distance(vector)
            rows = session.execute(
                select(EmbeddingRow.document_id, distance.label("distance"))
                .where(EmbeddingRow.model_id == model_id, EmbeddingRow.corpus_id == corpus)
                .order_by(distance, EmbeddingRow.document_id)
                .limit(k)
            ).all()
            return [(id_, float(1 - value)) for id_, value in rows]

    def save_evaluation(self, id_: str, payload: dict):
        with self.engine.begin() as connection:
            connection.execute(
                insert(EvaluationRow)
                .values(id=id_, completed=True, payload=payload)
                .on_conflict_do_update(
                    index_elements=[EvaluationRow.id], set_={"completed": True, "payload": payload}
                )
            )

    def evaluations(self) -> dict[str, dict]:
        with Session(self.engine) as session:
            return {
                r.id: r.payload
                for r in session.scalars(
                    select(EvaluationRow).where(EvaluationRow.completed.is_(True))
                )
            }
