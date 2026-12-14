"""Découpage des documents en extraits (chunks) qui suivent les sections du document."""
import hashlib
import re
from dataclasses import dataclass

from .loaders import Document

SENTENCE_RE = re.compile(r"(?<=[.!?:])\s+(?=[A-ZÀ-ÖØ-Ý0-9«\"(-])")
PREAMBLE = "Présentation"  # bloc avant la 1re section : ligne « Rubrique / Portail / Contact / Délai… »
MAX_PREAMBLE = 400


@dataclass
class Chunk:
    id: str
    text: str  # texte indexé : contexte (document + référence + section) suivi du contenu
    body: str  # contenu seul, affiché comme extrait et envoyé au LLM
    metadata: dict


def _split_long(text: str, size: int, overlap: int) -> list[str]:
    """Découpe un texte trop long par paragraphes puis par phrases, avec un recouvrement en phrases entières."""
    units: list[str] = []
    for para in [p.strip() for p in text.split("\n") if p.strip()]:
        if len(para) <= size:
            units.append(para)
        else:
            units.extend(s.strip() for s in SENTENCE_RE.split(para) if s.strip())

    parts, current = [], []
    for unit in units:
        if current and len("\n".join(current + [unit])) > size:
            parts.append("\n".join(current))
            tail, kept = [], 0
            for prev in reversed(current):  # recouvrement : dernières phrases du morceau précédent
                if kept + len(prev) > overlap:
                    break
                tail.insert(0, prev)
                kept += len(prev)
            current = tail
        current.append(unit)
    if current:
        parts.append("\n".join(current))
    return parts


def chunk_document(doc: Document, size: int = 900, overlap: int = 150, min_size: int = 200) -> list[Chunk]:
    sections = list(doc.sections)
    # La ligne de référence contient souvent des faits clés (URL, contact, délai) : on la répète dans chaque extrait.
    preamble = ""
    if sections and sections[0].heading == PREAMBLE and len(sections[0].text) <= MAX_PREAMBLE and len(sections) > 1:
        preamble = sections.pop(0).text

    # Fusionne une section trop courte avec la suivante.
    merged: list[tuple[str, str, int | None]] = []
    pending = None
    for i, s in enumerate(sections):
        heading, body, page = s.heading, s.text, s.page
        if pending:
            p_heading, p_body, p_page = pending
            body = f"{p_heading}\n{p_body}\n\n{body}".strip()
            page, pending = p_page or page, None
        if len(body) < min_size and i < len(sections) - 1:
            pending = (heading, body, page)
            continue
        merged.append((heading, body, page))
    if pending:
        merged.append(pending)

    chunks: list[Chunk] = []
    for heading, body, page in merged:
        for part in _split_long(body, size, overlap):
            index = len(chunks)
            context = f"{doc.title}\nCatégorie : {doc.category}"
            if preamble:
                context += f"\n{preamble}"
            context += f"\nSection : {heading}"
            chunks.append(Chunk(
                id=hashlib.sha1(f"{doc.source}#{index}".encode(), usedforsecurity=False).hexdigest()[:16],
                text=f"{context}\n\n{part}",
                body=f"{preamble}\n{part}" if preamble else part,
                metadata={
                    "doc_id": doc.doc_id,
                    "source": doc.source,
                    "title": doc.title,
                    "category": doc.category,
                    "section": heading,
                    "page": page or 0,
                    "chunk_index": index,
                    "format": doc.source.rsplit(".", 1)[-1].lower(),
                },
            ))
    return chunks


def chunk_corpus(docs: list[Document], size: int = 900, overlap: int = 150) -> list[Chunk]:
    return [c for d in docs for c in chunk_document(d, size, overlap)]
