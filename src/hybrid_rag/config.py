"""Runtime configuration. Every field can be overridden with a RAG_* environment variable."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Provider = Literal["ollama", "openai", "anthropic"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RAG_", env_file=".env", extra="ignore")

    # --- storage / corpus ---
    corpus_dir: Path = Path("data/corpus")
    chroma_dir: Path = Path("var/chroma")
    collection: str = "docs"

    # --- chunking (sizes are whitespace-delimited words, see chunking.py) ---
    chunk_size: int = Field(default=120, ge=20)
    chunk_overlap: int = Field(default=30, ge=0)

    # --- local retrieval models (fastembed / ONNX, CPU) ---
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    reranker_model: str = "Xenova/ms-marco-MiniLM-L-6-v2"
    model_cache_dir: Path | None = None

    # --- retrieval ---
    candidate_k: int = Field(default=20, ge=1)  # per-retriever depth before fusion
    top_k: int = Field(default=5, ge=1)  # passages handed to the generator
    rrf_k: int = Field(default=60, ge=1)
    # Abstain before generation when the best cross-encoder logit is below this value.
    # Calibrated on the dev split of data/eval/questions.jsonl (`rag eval calibrate`).
    rerank_min_score: float = 0.0

    # --- generation ---
    llm_provider: Provider = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"
    ollama_num_ctx: int = 4096
    openai_api_key: str | None = Field(
        default=None, validation_alias=AliasChoices("RAG_OPENAI_API_KEY", "OPENAI_API_KEY")
    )
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str | None = Field(
        default=None, validation_alias=AliasChoices("RAG_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY")
    )
    anthropic_model: str = "claude-sonnet-5-5"
    llm_timeout_s: float = 300.0
    llm_max_tokens: int = 700

    # --- claim-support judge (defaults to the generation provider/model) ---
    judge_provider: Provider | None = None
    judge_model: str | None = None

    # --- citations ---
    min_excerpt_chars: int = 12

    @model_validator(mode="after")
    def _check_chunking(self) -> Self:
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
