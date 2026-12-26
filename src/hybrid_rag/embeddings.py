"""Local dense embeddings and cross-encoder reranking (fastembed / ONNX Runtime, CPU only).

Both are hidden behind small protocols so tests can inject deterministic fakes and never
download a model.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol


class Embedder(Protocol):
    @property
    def name(self) -> str: ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class Reranker(Protocol):
    @property
    def name(self) -> str: ...

    def score(self, query: str, documents: list[str]) -> list[float]: ...


class FastEmbedEmbedder:
    """Lazy wrapper: the model is downloaded/loaded on first use, not at import time."""

    def __init__(self, model_name: str, cache_dir: Path | None = None) -> None:
        self._name = model_name
        self._cache_dir = cache_dir
        self._model: Any = None

    @property
    def name(self) -> str:
        return self._name

    def _load(self) -> Any:
        if self._model is None:
            from fastembed import TextEmbedding  # noqa: PLC0415 - heavy import, keep lazy

            cache = str(self._cache_dir) if self._cache_dir else None
            self._model = TextEmbedding(model_name=self._name, cache_dir=cache)
        return self._model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[float(x) for x in vec] for vec in self._load().embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return [float(x) for x in next(iter(self._load().query_embed(text)))]


class FastEmbedReranker:
    def __init__(self, model_name: str, cache_dir: Path | None = None) -> None:
        self._name = model_name
        self._cache_dir = cache_dir
        self._model: Any = None

    @property
    def name(self) -> str:
        return self._name

    def _load(self) -> Any:
        if self._model is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder  # noqa: PLC0415

            cache = str(self._cache_dir) if self._cache_dir else None
            self._model = TextCrossEncoder(model_name=self._name, cache_dir=cache)
        return self._model

    def score(self, query: str, documents: list[str]) -> list[float]:
        if not documents:
            return []
        return [float(s) for s in self._load().rerank(query, documents)]
