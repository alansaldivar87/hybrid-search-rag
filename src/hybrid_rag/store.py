"""ChromaDB persistence. Chroma is the single source of truth for chunks.

The BM25 index is rebuilt in memory from this store, so the keyword and vector sides can never
drift apart: there is one write path.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import chromadb

from hybrid_rag.chunking import Chunk

_MODEL_KEY = "embedding_model"


class EmbeddingModelMismatchError(RuntimeError):
    """The collection was built with a different embedding model than the one configured."""


def _metadata(chunk: Chunk) -> dict[str, str | int]:
    return {
        "doc_id": chunk.doc_id,
        "title": chunk.title,
        "doc_type": chunk.doc_type,
        "section": chunk.section,
        "source_path": chunk.source_path,
        "start_char": chunk.start_char,
        "end_char": chunk.end_char,
        "ordinal": chunk.ordinal,
    }


def _chunk(chunk_id: str, text: str, meta: dict[str, Any]) -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        doc_id=str(meta["doc_id"]),
        title=str(meta["title"]),
        doc_type=str(meta["doc_type"]),
        section=str(meta["section"]),
        source_path=str(meta["source_path"]),
        start_char=int(meta["start_char"]),
        end_char=int(meta["end_char"]),
        ordinal=int(meta["ordinal"]),
        text=text,
    )


class ChunkStore:
    def __init__(self, path: Path, collection: str, embedding_model: str) -> None:
        path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(path))
        self._name = collection
        self._embedding_model = embedding_model
        self._collection = self._open()

    def _open(self) -> Any:
        # embedding_function=None: vectors are always supplied by us, so Chroma can never
        # silently embed with its own default model.
        collection = self._client.get_or_create_collection(
            name=self._name,
            metadata={"hnsw:space": "cosine", _MODEL_KEY: self._embedding_model},
            embedding_function=None,
        )
        stored = (collection.metadata or {}).get(_MODEL_KEY)
        if stored != self._embedding_model:
            raise EmbeddingModelMismatchError(
                f"collection '{self._name}' holds vectors from '{stored}' but the configured "
                f"model is '{self._embedding_model}'. Re-ingest with reset=true."
            )
        return collection

    def reset(self) -> None:
        self._client.delete_collection(self._name)
        self._collection = self._open()

    def count(self) -> int:
        return int(self._collection.count())

    def all_chunks(self) -> list[Chunk]:
        got = self._collection.get(include=["documents", "metadatas"])
        chunks = [
            _chunk(cid, text, cast("dict[str, Any]", meta))
            for cid, text, meta in zip(
                got["ids"], got["documents"] or [], got["metadatas"] or [], strict=True
            )
        ]
        return sorted(chunks, key=lambda c: (c.doc_id, c.ordinal))

    def add(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        if chunks:
            self._collection.add(
                ids=[c.chunk_id for c in chunks],
                documents=[c.text for c in chunks],
                metadatas=[_metadata(c) for c in chunks],
                embeddings=embeddings,
            )

    def update_metadata(self, chunks: list[Chunk]) -> None:
        """Refresh offsets/ordinals of unchanged chunks without re-embedding them."""
        if chunks:
            self._collection.update(
                ids=[c.chunk_id for c in chunks], metadatas=[_metadata(c) for c in chunks]
            )

    def delete(self, chunk_ids: list[str]) -> None:
        if chunk_ids:
            self._collection.delete(ids=chunk_ids)

    def query(self, embedding: list[float], k: int) -> list[tuple[str, float]]:
        """Return ``(chunk_id, cosine_similarity)`` for the k nearest chunks."""
        n = min(k, self.count())
        if n == 0:
            return []
        res = self._collection.query(
            query_embeddings=[embedding], n_results=n, include=["distances"]
        )
        distances = (res["distances"] or [[]])[0]
        return [(cid, 1.0 - float(d)) for cid, d in zip(res["ids"][0], distances, strict=True)]
