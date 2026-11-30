"""Relational version boundaries and pgvector dimension integrity."""

import os

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CorpusRow(Base):
    __tablename__ = "corpus_versions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)


class DocumentRow(Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    corpus_id: Mapped[str] = mapped_column(ForeignKey("corpus_versions.id"), primary_key=True)
    family_id: Mapped[str] = mapped_column(String)
    title: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    domain: Mapped[str] = mapped_column(String)
    source_label: Mapped[str] = mapped_column(Text)


class ModelRow(Base):
    __tablename__ = "model_versions"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    revision: Mapped[str] = mapped_column(String)
    dimension: Mapped[int] = mapped_column(Integer)
    __table_args__ = (UniqueConstraint("id", "dimension"), CheckConstraint("dimension > 0"))


class EmbeddingRow(Base):
    __tablename__ = "embeddings"
    document_id: Mapped[str] = mapped_column(String, primary_key=True)
    corpus_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    model_id: Mapped[str] = mapped_column(String, primary_key=True)
    dimension: Mapped[int] = mapped_column(Integer)
    embedding = mapped_column(Vector(), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["document_id", "corpus_id"], ["documents.id", "documents.corpus_id"]),
        ForeignKeyConstraint(
            ["model_id", "dimension"], ["model_versions.id", "model_versions.dimension"]
        ),
        CheckConstraint("vector_dims(embedding) = dimension"),
    )


class ActiveRow(Base):
    __tablename__ = "active_indexes"
    name: Mapped[str] = mapped_column(String, primary_key=True)
    model_id: Mapped[str] = mapped_column(ForeignKey("model_versions.id"))
    corpus_id: Mapped[str] = mapped_column(ForeignKey("corpus_versions.id"))


class EvaluationRow(Base):
    __tablename__ = "evaluation_runs"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    payload: Mapped[dict] = mapped_column(JSON)


def make_engine(url: str | None = None):
    return create_engine(
        url
        or os.environ.get(
            "SETU_DATABASE_URL", "postgresql+psycopg://setu:setu_local_only@127.0.0.1:55432/setu"
        ),
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=0,
        connect_args={"connect_timeout": 5},
    )
