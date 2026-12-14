"""Chargement des documents du corpus (PDF, DOCX, Markdown) en sections titrées."""
import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from .textutils import squash

SUPPORTED = {".pdf", ".docx", ".md", ".txt"}

# En-tête institutionnel répété en haut de chaque PDF/DOCX : « Université de Haute-Alsace (UHA) — IUT de Colmar | <Catégorie> »
HEADER_RE = re.compile(r"^Universit[ée] de Haute-Alsace \(UHA\)\s*(?:—|–|-{1,2})\s*IUT de Colmar\s*\|\s*(?P<cat>.+)$")
# Titre de section numéroté : « 2. Accès au portail documentaire et authentification »
NUM_HEADING_RE = re.compile(r"^\d{1,2}\.\s+[A-ZÀ-ÖØ-Ý].{2,110}$")
BULLET_RE = re.compile(r"^\s*[•●▪◦\-–\*]\s+")


@dataclass
class Section:
    heading: str
    text: str
    page: int | None = None


@dataclass
class Document:
    source: str  # chemin relatif au corpus, avec des « / »
    title: str
    category: str
    sections: list[Section] = field(default_factory=list)

    @property
    def doc_id(self) -> str:
        return hashlib.sha1(self.source.encode(), usedforsecurity=False).hexdigest()[:12]

    @property
    def text(self) -> str:
        return "\n\n".join(f"{s.heading}\n{s.text}".strip() for s in self.sections)


def _clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace(" ", " ").replace(" ", " ").replace("\r", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _category_from_folder(path: Path, root: Path) -> str:
    rel = path.relative_to(root)
    folder = rel.parts[0] if len(rel.parts) > 1 else "Général"
    return re.sub(r"^\d+_", "", folder).replace("_", " ")


def _title_from_filename(path: Path) -> str:
    return re.sub(r"^\d+_", "", path.stem).replace("_", " ")


def _split_header(lines: list[str]) -> tuple[list[str], str | None]:
    """Retire l'en-tête institutionnel (premières lignes) et renvoie la catégorie qu'il contient."""
    for i, line in enumerate(lines[:3]):
        m = HEADER_RE.match(line.strip())
        if m:
            return lines[:i] + lines[i + 1:], m.group("cat").strip()
    return lines, None


def _sections_from_lines(lines: list[str], is_heading, join_wrapped: bool) -> list[Section]:
    """Regroupe des lignes en sections. Le premier bloc avant tout titre devient « Présentation »."""
    sections: list[Section] = []
    heading, buf = "Présentation", []

    def flush():
        body = "\n".join(buf).strip()
        if body or heading != "Présentation":
            sections.append(Section(heading=heading, text=body))

    for raw in lines:
        line = raw.strip()
        if not line:
            buf.append("")
            continue
        if is_heading(line):
            flush()
            heading, buf = line, []
            continue
        if join_wrapped and buf and buf[-1] and not BULLET_RE.match(line) and not buf[-1].endswith((".", ":", "!", "?")):
            buf[-1] = f"{buf[-1]} {line}"  # ligne coupée par la mise en page PDF
        else:
            buf.append(BULLET_RE.sub("- ", line))
    flush()
    for s in sections:
        s.text = re.sub(r"\n{3,}", "\n\n", s.text).strip()
    return sections


def load_markdown(path: Path) -> tuple[str | None, str | None, list[Section]]:
    text = _clean(path.read_text(encoding="utf-8"))
    title, category = None, None
    lines = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# ") and title is None:
            title = stripped[2:].strip()
            continue
        m = re.match(r"^\*\*Cat[ée]gorie\s*:\*\*\s*(.+)$", stripped)
        if m:
            category = m.group(1).strip()
            continue
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            continue
        lines.append(line.replace("**", ""))

    def is_heading(line):
        return bool(re.match(r"^#{2,6}\s+", line))

    sections = _sections_from_lines(lines, is_heading, join_wrapped=False)
    for s in sections:
        s.heading = re.sub(r"^#{2,6}\s+", "", s.heading)
    return title, category, sections


def load_docx(path: Path) -> tuple[str | None, str | None, list[Section]]:
    from docx import Document as DocxDocument  # import tardif : dépendance lourde

    doc = DocxDocument(str(path))
    title, lines, heading_marks = None, [], set()
    for p in doc.paragraphs:
        text = _clean(p.text)
        if not text:
            continue
        style = (p.style.name or "").lower() if p.style is not None else ""
        if style == "title" and title is None:
            title = text
        elif style.startswith("heading") or style.startswith("titre"):
            lines.append(text)
            heading_marks.add(text)
        elif "list" in style or "liste" in style:
            lines.append(f"- {text}")
        else:
            lines.append(text)
    for table in doc.tables:
        for row in table.rows:
            cells = [_clean(c.text) for c in row.cells]
            lines.append(" | ".join(c for c in cells if c))
    lines, category = _split_header(lines)
    sections = _sections_from_lines(lines, lambda line: line in heading_marks or bool(NUM_HEADING_RE.match(line)), join_wrapped=False)
    return title, category, sections


def load_pdf(path: Path) -> tuple[str | None, str | None, list[Section]]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    meta_title = None
    try:
        meta_title = (reader.metadata.title or "").strip() if reader.metadata else None
    except Exception:  # métadonnées corrompues : on se rabat sur le contenu
        meta_title = None

    all_lines: list[tuple[str, int]] = []
    for page_no, page in enumerate(reader.pages, start=1):
        for line in _clean(page.extract_text() or "").split("\n"):
            all_lines.append((line, page_no))

    lines = [line for line, _ in all_lines]
    lines, category = _split_header(lines)
    title, lines = _take_title(lines, meta_title)

    page_of = {}
    for line, page_no in all_lines:
        page_of.setdefault(line.strip(), page_no)

    sections = _sections_from_lines(lines, lambda line: bool(NUM_HEADING_RE.match(line)), join_wrapped=True)
    for s in sections:
        s.page = page_of.get(s.heading, 1)
    return title, category, sections


def _take_title(lines: list[str], meta_title: str | None) -> tuple[str | None, list[str]]:
    """Retire le titre du début du texte. Un titre long est souvent coupé sur deux lignes par la mise en page :
    on consomme alors les lignes tant qu'elles reconstituent le titre des métadonnées du PDF."""
    start = next((i for i, line in enumerate(lines) if line.strip()), None)
    if start is None:
        return meta_title, lines
    if meta_title:
        target, acc, end = squash(meta_title), "", start
        while end < len(lines) and len(acc) < len(target):
            candidate = acc + squash(lines[end])
            if not candidate or not target.startswith(candidate):
                break
            acc, end = candidate, end + 1
        if acc and len(acc) >= 0.6 * len(target):
            return meta_title, lines[:start] + lines[end:]
    return lines[start].strip(), lines[:start] + lines[start + 1:]


def load_text(path: Path) -> tuple[str | None, str | None, list[Section]]:
    lines = _clean(path.read_text(encoding="utf-8")).split("\n")
    sections = _sections_from_lines(lines, lambda line: bool(NUM_HEADING_RE.match(line)), join_wrapped=False)
    return None, None, sections


LOADERS = {".pdf": load_pdf, ".docx": load_docx, ".md": load_markdown, ".txt": load_text}


def load_document(path: Path, root: Path) -> Document:
    title, category, sections = LOADERS[path.suffix.lower()](path)
    return Document(
        source=path.relative_to(root).as_posix(),
        title=(title or _title_from_filename(path)).replace(" -- ", " — "),
        category=category or _category_from_folder(path, root),
        sections=sections,
    )


def iter_corpus(root: Path):
    """Renvoie les documents du corpus triés par chemin, en ignorant les fichiers non pris en charge."""
    root = Path(root)
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED and not path.name.startswith((".", "~$")):
            yield path


def load_corpus(root: Path) -> list[Document]:
    docs = [load_document(p, Path(root)) for p in iter_corpus(root)]
    # Un même dossier doit porter une seule catégorie : on retient l'intitulé majoritaire des en-têtes.
    by_folder: dict[str, list[Document]] = {}
    for d in docs:
        by_folder.setdefault(d.source.rsplit("/", 1)[0], []).append(d)
    for group in by_folder.values():
        names = [d.category for d in group]
        majority = max(set(names), key=names.count)
        for d in group:
            d.category = majority
    return docs
