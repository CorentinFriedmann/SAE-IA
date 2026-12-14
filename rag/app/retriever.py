"""Recherche hybride : similarité vectorielle (ChromaDB) + BM25 lexical, fusionnées par Reciprocal Rank Fusion."""
import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

from .store import VectorStore
from .textutils import fold

STOPWORDS = set(fold("""
a au aux avec ce ces cet cette comment dans de des du elle en est et etre il ils je la le les leur lui ma mais me
mes mon ne nous on ou par pas pour qu que quel quelle quels quelles qui sa se ses son sur ta te tes ton tu un une vos
votre vous y d l j m n s t c qu est-ce faut peut puis dois doit sont ai as avez avons fait faire quoi
""").split())


def tokenize(text: str) -> list[str]:
    tokens = []
    for tok in re.findall(r"[a-z0-9]+", fold(text)):
        if tok in STOPWORDS or len(tok) < 2:
            continue
        if len(tok) > 4 and tok.endswith(("s", "x")):  # pluriel simple
            tok = tok[:-1]
        tokens.append(tok)
    return tokens


@dataclass
class Hit:
    id: str
    text: str
    metadata: dict
    score: float | None  # similarité cosinus (None si trouvé uniquement par BM25)
    rank_score: float  # score de fusion RRF

    @property
    def body(self) -> str:
        return self.metadata.get("body") or self.text

    def as_source(self, n: int) -> dict:
        m = self.metadata
        return {
            "ref": n, "id": self.id, "title": m.get("title"), "category": m.get("category"),
            "source": m.get("source"), "section": m.get("section"), "page": m.get("page") or None,
            "score": self.score, "excerpt": self.body[:600],
        }


class Retriever:
    def __init__(self, store: VectorStore, embedder, candidates: int = 20, hybrid: bool = True, rrf_k: int = 60,
                 max_per_doc: int = 2):
        self.store = store
        self.max_per_doc = max_per_doc
        self.embedder = embedder
        self.candidates = candidates
        self.hybrid = hybrid
        self.rrf_k = rrf_k
        self._index: tuple[list[dict], BM25Okapi | None] = ([], None)
        self.refresh()

    def refresh(self):
        """Reconstruit l'index BM25 à partir de la collection. Les documents et l'index sont remplacés ensemble,
        pour qu'une recherche concurrente ne mélange jamais l'ancien et le nouveau."""
        docs = self.store.all() if self.hybrid else []
        self._index = (docs, BM25Okapi([tokenize(d["text"]) for d in docs]) if docs else None)

    def search(self, query: str, k: int = 5) -> list[Hit]:
        count = self.store.count()
        if count == 0:
            return []
        if self.hybrid and len(self._index[0]) != count:  # collection modifiée par un autre processus
            self.refresh()
        docs, bm25 = self._index
        dense = self.store.query(self.embedder.embed_query(query), self.candidates)
        fused: dict[str, dict] = {}
        for rank, d in enumerate(dense):
            fused[d["id"]] = {**d, "rrf": 1.0 / (self.rrf_k + rank + 1)}

        if bm25 is not None:
            scores = bm25.get_scores(tokenize(query))
            ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:self.candidates]
            for rank, i in enumerate(ranked):
                if scores[i] <= 0:
                    break
                doc = docs[i]
                entry = fused.setdefault(doc["id"], {**doc, "score": None, "rrf": 0.0})
                entry["rrf"] += 1.0 / (self.rrf_k + rank + 1)

        # Au plus `max_per_doc` extraits par document : le contexte couvre plusieurs sources (utile quand
        # le même fait apparaît dans plusieurs documents, ou quand deux documents se contredisent).
        best, per_doc = [], {}
        for d in sorted(fused.values(), key=lambda d: d["rrf"], reverse=True):
            source = d["metadata"].get("source")
            if per_doc.get(source, 0) >= self.max_per_doc:
                continue
            per_doc[source] = per_doc.get(source, 0) + 1
            best.append(d)
            if len(best) == k:
                break
        return [Hit(id=d["id"], text=d["text"], metadata=d["metadata"], score=d.get("score"), rank_score=round(d["rrf"], 5))
                for d in best]
