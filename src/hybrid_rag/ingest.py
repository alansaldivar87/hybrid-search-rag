"""Corpus loading and incremental sync into the chunk store."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

from hybrid_rag.chunking import Chunk, chunk_document, parse_document
from hybrid_rag.embeddings import Embedder
from hybrid_rag.store import ChunkStore


@dataclass(frozen=True)
class IngestReport:
    documents: int
    chunks_total: int
    chunks_added: int
    chunks_deleted: int
    chunks_unchanged: int
    chunks_relocated: int  # same text, new offsets/ordinal: metadata refreshed, not re-embedded

    def as_dict(self) -> dict[str, int]:
        return asdict(self)


def read_source(path: Path) -> str:
    """Read a source file as LF-normalised text; all character offsets refer to this form."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def load_corpus(corpus_dir: Path, chunk_size: int, chunk_overlap: int) -> list[Chunk]:
    if not corpus_dir.is_dir():
        raise FileNotFoundError(f"corpus directory not found: {corpus_dir}")
    chunks: list[Chunk] = []
    doc_sources: dict[str, str] = {}
    for path in sorted(corpus_dir.rglob("*.md")):
        rel = path.relative_to(corpus_dir).as_posix()
        doc = parse_document(read_source(path), rel)
        if doc.doc_id in doc_sources:
            raise ValueError(
                f"duplicate doc_id '{doc.doc_id}' in {rel} and {doc_sources[doc.doc_id]}"
            )
        doc_sources[doc.doc_id] = rel
        chunks.extend(chunk_document(doc, chunk_size, chunk_overlap))
    return chunks


def sync_corpus(
    corpus_dir: Path,
    store: ChunkStore,
    embedder: Embedder,
    chunk_size: int,
    chunk_overlap: int,
    *,
    reset: bool = False,
) -> IngestReport:
    """Make the store mirror the corpus directory.

    Chunk ids are content hashes, so the diff is a set operation:
    new ids are embedded and added, vanished ids (edited text, deleted files, changed chunking
    config) are deleted, and surviving ids are left alone. Running it twice is a no-op.
    """
    if reset:
        store.reset()
    wanted = {c.chunk_id: c for c in load_corpus(corpus_dir, chunk_size, chunk_overlap)}
    existing = {c.chunk_id: c for c in store.all_chunks()}

    to_add = [c for cid, c in wanted.items() if cid not in existing]
    to_delete = [cid for cid in existing if cid not in wanted]
    relocated = [c for cid, c in wanted.items() if cid in existing and existing[cid] != c]

    # Add before delete: if embedding fails midway, the old chunks are still searchable.
    if to_add:
        store.add(to_add, embedder.embed_documents([c.index_text for c in to_add]))
    store.update_metadata(relocated)
    store.delete(to_delete)

    return IngestReport(
        documents=len({c.doc_id for c in wanted.values()}),
        chunks_total=len(wanted),
        chunks_added=len(to_add),
        chunks_deleted=len(to_delete),
        chunks_unchanged=len(wanted) - len(to_add),
        chunks_relocated=len(relocated),
    )
