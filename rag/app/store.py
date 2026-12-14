"""Base vectorielle ChromaDB : une collection par modèle d'embedding."""
import re

import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.errors import NotFoundError

from .chunking import Chunk


def collection_name(embed_model: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", embed_model).strip("-._")
    return f"corpus-{slug}"[:60].rstrip("-._")


def make_client(host: str = "", port: int = 8000, path: str = "./chroma_data"):
    settings = ChromaSettings(anonymized_telemetry=False)
    if host:
        return chromadb.HttpClient(host=host, port=port, settings=settings)
    return chromadb.PersistentClient(path=path, settings=settings)


class VectorStore:
    """La collection n'est jamais supprimée : une réindexation met à jour les extraits puis retire ceux qui ont disparu.
    Les recherches en cours voient donc toujours un index complet, y compris depuis un autre processus."""

    def __init__(self, client, embed_model: str):
        self.client = client
        self.name = collection_name(embed_model)
        self.embed_model = embed_model
        self.collection = self._open()

    def _open(self):
        return self.client.get_or_create_collection(
            name=self.name,
            metadata={"hnsw:space": "cosine", "embed_model": self.embed_model},
            embedding_function=None,
        )

    def _call(self, method: str, **kwargs):
        """Appel ChromaDB ; si la collection a été recréée ailleurs (autre UUID), on la rouvre une fois."""
        try:
            return getattr(self.collection, method)(**kwargs)
        except NotFoundError:
            self.collection = self._open()
            return getattr(self.collection, method)(**kwargs)

    def count(self) -> int:
        return self._call("count")

    def add(self, chunks: list[Chunk], embeddings: list[list[float]], batch: int = 256):
        for i in range(0, len(chunks), batch):
            part = chunks[i:i + batch]
            self._call("upsert",
                       ids=[c.id for c in part],
                       embeddings=embeddings[i:i + batch],
                       documents=[c.text for c in part],
                       metadatas=[{**c.metadata, "body": c.body} for c in part])

    def replace_all(self, chunks: list[Chunk], embeddings: list[list[float]]) -> int:
        """Synchronise la collection avec le corpus : ajoute ou met à jour, puis supprime les extraits obsolètes.
        Renvoie le nombre d'extraits supprimés."""
        before = set(self._call("get", include=[])["ids"])
        self.add(chunks, embeddings)
        stale = sorted(before - {c.id for c in chunks})
        if stale:
            self._call("delete", ids=stale)
        return len(stale)

    def query(self, embedding: list[float], n: int) -> list[dict]:
        n = max(1, min(n, self.count()))
        res = self._call("query", query_embeddings=[embedding], n_results=n,
                         include=["documents", "metadatas", "distances"])
        return [
            {"id": i, "text": d, "metadata": m, "score": round(1.0 - dist, 4)}
            for i, d, m, dist in zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0], strict=True)
        ]

    def all(self) -> list[dict]:
        res = self._call("get", include=["documents", "metadatas"])
        return [{"id": i, "text": d, "metadata": m} for i, d, m in zip(res["ids"], res["documents"], res["metadatas"], strict=True)]
