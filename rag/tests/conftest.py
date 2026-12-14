"""Fixtures : vrai corpus, embeddings lexicaux déterministes et faux LLM (aucun service externe requis)."""
import sys
from dataclasses import replace
from pathlib import Path

import chromadb
import pytest
from chromadb.config import Settings as ChromaSettings

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.embeddings import HashingEmbedder  # noqa: E402
from app.llm import GenerationStats, StreamResult  # noqa: E402
from app.pipeline import RagPipeline  # noqa: E402

CORPUS = Path(__file__).resolve().parents[2] / "data" / "corpus"


class FakeLLM:
    """Remplace Ollama : renvoie une réponse fixe et garde les messages reçus."""

    model = "fake-llm"

    def __init__(self, answer="D'après la documentation, voici la réponse [1]."):
        self.answer = answer
        self.calls: list[list[dict]] = []

    def chat(self, messages, model=None):
        self.calls.append(messages)
        return self.answer, GenerationStats(prompt_tokens=100, completion_tokens=10, eval_ms=1000)

    def stream(self, messages, result: StreamResult, model=None):
        self.calls.append(messages)
        for token in self.answer.split(" "):
            piece = token + " "
            result.text += piece
            yield piece
        result.stats = GenerationStats(prompt_tokens=100, completion_tokens=10, eval_ms=1000)

    def list_models(self):
        return ["fake-llm"]

    def ensure_models(self, *models):
        return []


@pytest.fixture(scope="session")
def corpus_dir():
    assert CORPUS.is_dir(), f"Corpus introuvable : {CORPUS}"
    return CORPUS


@pytest.fixture
def settings(corpus_dir, tmp_path):
    return replace(Settings(), corpus_dir=corpus_dir, chroma_host="", chroma_path=str(tmp_path / "chroma"),
                   auto_pull=False, min_score=0.0, top_k=5, candidates=20)


@pytest.fixture(scope="session")
def indexed(corpus_dir, tmp_path_factory):
    """Pipeline indexé une seule fois pour la session (l'indexation du corpus prend quelques secondes)."""
    path = tmp_path_factory.mktemp("chroma")
    client = chromadb.PersistentClient(path=str(path), settings=ChromaSettings(anonymized_telemetry=False))
    s = replace(Settings(), corpus_dir=corpus_dir, chroma_path=str(path), auto_pull=False, min_score=0.0)
    pipeline = RagPipeline(s, embedder=HashingEmbedder(), llm=FakeLLM(), client=client)
    pipeline.ingest()
    return pipeline


@pytest.fixture
def pipeline(indexed):
    """Pipeline indexé avec un faux LLM neuf et des réglages par défaut pour chaque test."""
    indexed.llm = FakeLLM()
    indexed.settings = replace(indexed.settings, min_score=0.0, top_k=5)
    return indexed
