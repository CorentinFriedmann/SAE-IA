"""Calcul des embeddings via l'API Ollama (/api/embed)."""
import hashlib
import math
import re

import httpx

from .llm import check
from .textutils import fold

# Préfixes attendus par certains modèles d'embedding (requête / document).
PREFIXES = {
    "nomic-embed-text": ("search_query: ", "search_document: "),
    "mxbai-embed-large": ("Represent this sentence for searching relevant passages: ", ""),
    "snowflake-arctic-embed": ("Represent this sentence for searching relevant passages: ", ""),
    "snowflake-arctic-embed2": ("query: ", ""),
    "multilingual-e5": ("query: ", "passage: "),
}


def _prefixes(model: str) -> tuple[str, str]:
    base = model.split(":")[0].split("/")[-1]
    for name in sorted(PREFIXES, key=len, reverse=True):  # le nom le plus spécifique d'abord
        if base.startswith(name):
            return PREFIXES[name]
    return "", ""


def _normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class OllamaEmbedder:
    def __init__(self, base_url: str, model: str, timeout: float = 600, batch_size: int = 16, keep_alive: str = "30m"):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.batch_size = batch_size
        self.keep_alive = keep_alive
        self.query_prefix, self.doc_prefix = _prefixes(model)
        self._client = httpx.Client(timeout=timeout)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        out: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            r = self._client.post(f"{self.base_url}/api/embed", json={
                "model": self.model, "input": batch, "truncate": True, "keep_alive": self.keep_alive,
            })
            check(r)
            vectors = r.json()["embeddings"]
            if len(vectors) != len(batch):
                raise RuntimeError(f"Ollama a renvoyé {len(vectors)} vecteurs pour {len(batch)} textes")
            out.extend(_normalize(v) for v in vectors)
        return out

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed([self.doc_prefix + t for t in texts])

    def embed_query(self, text: str) -> list[float]:
        return self._embed([self.query_prefix + text])[0]


class HashingEmbedder:
    """Embedder lexical déterministe, sans modèle : sert aux tests et au mode dégradé hors ligne."""

    def __init__(self, dim: int = 512):
        self.model = f"hashing-{dim}"
        self.dim = dim

    def _vec(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for tok in re.findall(r"[a-z0-9]{3,}", fold(text)):
            h = int(hashlib.md5(tok.encode(), usedforsecurity=False).hexdigest(), 16)
            vec[h % self.dim] += 1.0
        return _normalize(vec)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)
