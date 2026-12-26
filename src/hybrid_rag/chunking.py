"""Heading-aware chunking that keeps exact source offsets.

Every chunk is a verbatim slice ``raw[start_char:end_char]`` of the source file, so a
citation excerpt found inside a chunk can be mapped back to an exact position in the document.

Sizes are counted in whitespace-delimited words: a deliberate approximation that avoids
coupling chunking to one tokenizer. English prose runs ~1.3 tokens per word, so the default
120-word chunk is well inside the 512-token window of the embedding model and reranker.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_FENCE = re.compile(r"^\s*(```|~~~)")
_SENTENCE_GAP = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9`\"'(\[])")
_WORD = re.compile(r"\S+")


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    doc_type: str
    section: str
    source_path: str
    start_char: int
    end_char: int
    ordinal: int
    text: str

    @property
    def index_text(self) -> str:
        """Text that is embedded / BM25-indexed: the chunk plus its document and section context.

        Prefixing the reference means a query for ``POL-SEC-001`` or a section name can match a
        chunk whose body never repeats them. The prefix is *not* citable; excerpts are validated
        against ``text`` only.
        """
        return f"{self.doc_id} {self.title} > {self.section}\n{self.text}"


@dataclass(frozen=True)
class _Span:
    start: int
    end: int
    words: int


@dataclass(frozen=True)
class _Section:
    path: str
    units: list[_Span]


@dataclass(frozen=True)
class ParsedDocument:
    doc_id: str
    title: str
    doc_type: str
    source_path: str
    raw: str
    body_start: int


def parse_document(raw: str, source_path: str) -> ParsedDocument:
    """Read optional ``---`` front matter (flat ``key: value`` lines) and locate the body."""
    meta: dict[str, str] = {}
    body_start = 0
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 3)
        if end != -1:
            for line in raw[4:end].splitlines():
                key, sep, value = line.partition(":")
                if sep:
                    meta[key.strip()] = value.strip()
            body_start = end + len("\n---\n")
    stem = PurePosixPath(source_path).stem
    title = meta.get("title", "")
    if not title:
        match = re.search(r"^#\s+(.+?)\s*$", raw[body_start:], flags=re.MULTILINE)
        title = match.group(1) if match else stem
    return ParsedDocument(
        doc_id=meta.get("doc_id", stem),
        title=title,
        doc_type=meta.get("type", "document"),
        source_path=source_path,
        raw=raw,
        body_start=body_start,
    )


def _span(raw: str, start: int, end: int) -> _Span | None:
    """Trim whitespace from a span; return None if nothing is left."""
    while start < end and raw[start].isspace():
        start += 1
    while end > start and raw[end - 1].isspace():
        end -= 1
    if start == end:
        return None
    return _Span(start, end, len(raw[start:end].split()))


def _split_oversized(raw: str, span: _Span, size: int) -> list[_Span]:
    """Hard-split a unit that alone exceeds the chunk size (e.g. a huge code block)."""
    if span.words <= size:
        return [span]
    words = list(_WORD.finditer(raw, span.start, span.end))
    out: list[_Span] = []
    for i in range(0, len(words), size):
        window = words[i : i + size]
        out.append(_Span(window[0].start(), window[-1].end(), len(window)))
    return out


def _paragraph_units(raw: str, start: int, end: int) -> list[_Span]:
    """Split a prose paragraph into sentence spans."""
    units: list[_Span] = []
    cursor = start
    for gap in _SENTENCE_GAP.finditer(raw, start, end):
        if (unit := _span(raw, cursor, gap.start())) is not None:
            units.append(unit)
        cursor = gap.end()
    if (unit := _span(raw, cursor, end)) is not None:
        units.append(unit)
    return units


def _sections(doc: ParsedDocument) -> list[_Section]:
    """Walk the body line by line, producing sections made of sentence/list-item/code units."""
    raw = doc.raw
    sections: list[_Section] = []
    stack: list[tuple[int, str]] = []
    units: list[_Span] = []
    path = doc.title
    para_start: int | None = None
    para_is_item = False
    fence_start: int | None = None
    seen_title = False

    def flush_paragraph(end: int) -> None:
        nonlocal para_start, para_is_item
        if para_start is not None:
            if para_is_item:  # a list item stays whole so a numbered step is never split
                if (unit := _span(raw, para_start, end)) is not None:
                    units.append(unit)
            else:
                units.extend(_paragraph_units(raw, para_start, end))
        para_start, para_is_item = None, False

    def flush_section() -> None:
        nonlocal units
        if units:
            sections.append(_Section(path, units))
        units = []

    pos = doc.body_start
    for line in raw[doc.body_start :].splitlines(keepends=True):
        line_start, pos = pos, pos + len(line)
        if fence_start is not None:  # inside a fenced code block: keep it as one unit
            if _FENCE.match(line):
                if (unit := _span(raw, fence_start, pos)) is not None:
                    units.append(unit)
                fence_start = None
            continue
        if _FENCE.match(line):
            flush_paragraph(line_start)
            fence_start = line_start
            continue
        heading = _HEADING.match(line.rstrip("\n"))
        if heading:
            flush_paragraph(line_start)
            flush_section()
            level, text = len(heading.group(1)), heading.group(2)
            if level == 1 and not seen_title:
                seen_title = True  # the H1 is the document title, not a section of its own
                continue
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, text))
            path = " > ".join(name for _, name in stack)
            continue
        if not line.strip():
            flush_paragraph(line_start)
            continue
        if _LIST_ITEM.match(line):  # each list item is its own unit so steps stay intact
            flush_paragraph(line_start)
            para_start, para_is_item = line_start, True
            continue
        if para_start is None:
            para_start = line_start
    if fence_start is not None and (unit := _span(raw, fence_start, pos)) is not None:
        units.append(unit)  # unterminated fence: keep the content rather than drop it
    flush_paragraph(pos)
    flush_section()
    return sections


def _pack(units: list[_Span], size: int, overlap: int) -> list[list[_Span]]:
    """Greedily pack units into chunks of at most ``size`` words, carrying ``overlap`` words."""
    groups: list[list[_Span]] = []
    current: list[_Span] = []
    words = 0
    for unit in units:
        if current and words + unit.words > size:
            groups.append(current)
            tail: list[_Span] = []
            tail_words = 0
            for prev in reversed(current):
                # Never let the carried tail crowd out the incoming unit.
                if tail_words + prev.words > overlap or tail_words + prev.words + unit.words > size:
                    break
                tail.insert(0, prev)
                tail_words += prev.words
            current, words = tail, tail_words
        current.append(unit)
        words += unit.words
    if current:
        groups.append(current)
    return groups


def chunk_document(doc: ParsedDocument, chunk_size: int, chunk_overlap: int) -> list[Chunk]:
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")
    chunks: list[Chunk] = []
    seen: dict[str, int] = {}
    for section in _sections(doc):
        units = [part for u in section.units for part in _split_oversized(doc.raw, u, chunk_size)]
        for group in _pack(units, chunk_size, chunk_overlap):
            start, end = group[0].start, group[-1].end
            text = doc.raw[start:end]
            # Content-addressed id: unchanged text keeps its id (and its embedding) across
            # re-ingestion; edited text gets a new id and the old one is deleted by the sync.
            digest = hashlib.sha256(
                "\x1f".join((doc.doc_id, section.path, text)).encode("utf-8")
            ).hexdigest()[:20]
            repeat = seen.get(digest, 0)
            seen[digest] = repeat + 1
            chunks.append(
                Chunk(
                    chunk_id=digest if repeat == 0 else f"{digest}-{repeat}",
                    doc_id=doc.doc_id,
                    title=doc.title,
                    doc_type=doc.doc_type,
                    section=section.path,
                    source_path=doc.source_path,
                    start_char=start,
                    end_char=end,
                    ordinal=len(chunks),
                    text=text,
                )
            )
    return chunks
