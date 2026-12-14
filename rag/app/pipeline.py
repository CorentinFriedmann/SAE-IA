"""Pipeline RAG : ingestion du corpus, recherche des extraits puis génération de la réponse."""
import logging
import re
import threading
import time
from collections import Counter
from collections.abc import Iterator

from .chunking import chunk_corpus
from .config import Settings
from .embeddings import OllamaEmbedder
from .llm import GenerationStats, OllamaChat, StreamResult
from .loaders import load_corpus
from .prompts import REFUSAL, build_messages, is_refusal
from .retriever import Hit, Retriever
from .store import VectorStore, make_client

log = logging.getLogger("rag")
CITATION_RE = re.compile(r"\[(\d{1,2})\]")
# Début typique d'une relance qui dépend de la question précédente.
FOLLOW_UP_RE = re.compile(
    r"^(et|mais|aussi|sinon|alors|dans ce cas|pareil|idem|même chose|ça|cela|ceci|celui|celle|ceux|lui|là)\b", re.I)


def _ms(start: float) -> float:
    return round((time.perf_counter() - start) * 1000, 1)


def cited_refs(answer: str, n_sources: int) -> list[int]:
    return sorted({int(n) for n in CITATION_RE.findall(answer) if 1 <= int(n) <= n_sources})


class RagPipeline:
    def __init__(self, settings: Settings, embedder=None, llm=None, client=None):
        self.settings = settings
        self.embedder = embedder or OllamaEmbedder(settings.ollama_url, settings.embed_model,
                                                   timeout=settings.request_timeout, keep_alive=settings.llm_keep_alive)
        self.llm = llm or OllamaChat(settings.ollama_url, settings.llm_model, settings.llm_temperature,
                                     settings.llm_num_ctx, settings.llm_keep_alive, settings.request_timeout)
        client = client or make_client(settings.chroma_host, settings.chroma_port, settings.chroma_path)
        self.store = VectorStore(client, self.embedder.model)
        self.retriever = Retriever(self.store, self.embedder, settings.candidates, settings.hybrid)
        self._ingest_lock = threading.Lock()
        self.last_ingest: dict | None = None

    # --- Ingestion -------------------------------------------------------------------------------

    def ingest(self) -> dict:
        """Indexe le corpus. La collection est synchronisée (ajout, mise à jour, suppression des extraits obsolètes)
        sans jamais être vidée : le service continue de répondre pendant une réindexation."""
        with self._ingest_lock:
            t0 = time.perf_counter()
            docs = load_corpus(self.settings.corpus_dir)
            if not docs:
                raise RuntimeError(f"Aucun document trouvé dans {self.settings.corpus_dir}")
            chunks = chunk_corpus(docs, self.settings.chunk_size, self.settings.chunk_overlap)
            load_ms = _ms(t0)

            t1 = time.perf_counter()
            vectors = self.embedder.embed_documents([c.text for c in chunks])
            embed_ms = _ms(t1)

            removed = self.store.replace_all(chunks, vectors)
            self.retriever.refresh()
            self.last_ingest = {
                "documents": len(docs),
                "chunks": len(chunks),
                "removed_chunks": removed,
                "formats": dict(Counter(d.source.rsplit(".", 1)[-1] for d in docs)),
                "embed_model": self.embedder.model,
                "dimension": len(vectors[0]) if vectors else 0,
                "load_ms": load_ms,
                "embed_ms": embed_ms,
                "chunks_per_s": round(len(chunks) / (embed_ms / 1000), 2) if embed_ms else None,
                "total_ms": _ms(t0),
            }
            log.info("Ingestion terminée : %s", self.last_ingest)
            return self.last_ingest

    def ensure_index(self) -> bool:
        """Indexe le corpus si la collection est vide. Renvoie True si une ingestion a eu lieu."""
        if self.store.count() == 0:
            self.ingest()
            return True
        return False

    # --- Recherche et génération -------------------------------------------------------------------

    def _search_query(self, question: str, history: list[dict] | None) -> str:
        """Une relance courte (« et sur Android ? », « et si je change de mot de passe ? ») est complétée par la
        dernière question qui n'était pas elle-même une relance. Une question complète est cherchée telle quelle,
        même si elle est courte, pour ne pas mélanger deux sujets."""
        if len(question.split()) > 10 or not FOLLOW_UP_RE.match(question.strip()):
            return question
        previous = [str(t["content"]) for t in (history or []) if t.get("role") == "user" and t.get("content")]
        anchor = next((q for q in reversed(previous) if not FOLLOW_UP_RE.match(q.strip())), None)
        return f"{anchor[:500]} {question}" if anchor else question

    def retrieve(self, question: str, k: int | None = None, history: list[dict] | None = None) -> tuple[list[Hit], float]:
        t0 = time.perf_counter()
        hits = self.retriever.search(self._search_query(question, history), k or self.settings.top_k)
        return hits, _ms(t0)

    def _gate(self, hits: list[Hit]) -> bool:
        """True si les extraits sont jugés trop peu pertinents pour interroger le LLM."""
        if not hits:
            return True
        best = max((h.score for h in hits if h.score is not None), default=None)
        return self.settings.min_score > 0 and best is not None and best < self.settings.min_score

    def _result(self, question, answer, hits, retrieval_ms, ttft_ms, total_ms, stats: GenerationStats, gated: bool) -> dict:
        sources = [h.as_source(n) for n, h in enumerate(hits, start=1)]
        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "cited": cited_refs(answer, len(sources)),
            "refused": gated or is_refusal(answer),
            "model": self.llm.model,
            "embed_model": self.embedder.model,
            "timings": {"retrieval_ms": retrieval_ms, "ttft_ms": ttft_ms, "total_ms": total_ms, **stats.as_dict()},
        }

    def ask(self, question: str, k: int | None = None, history: list[dict] | None = None) -> dict:
        t0 = time.perf_counter()
        hits, retrieval_ms = self.retrieve(question, k, history)
        if self._gate(hits):
            return self._result(question, REFUSAL, [], retrieval_ms, 0.0, _ms(t0), GenerationStats(), True)
        answer, stats = self.llm.chat(build_messages(question, hits, history))
        total = _ms(t0)
        return self._result(question, answer.strip(), hits, retrieval_ms, None, total, stats, False)

    def ask_stream(self, question: str, k: int | None = None, history: list[dict] | None = None) -> Iterator[dict]:
        """Événements : sources, puis token (plusieurs), puis done (réponse complète et mesures)."""
        t0 = time.perf_counter()
        hits, retrieval_ms = self.retrieve(question, k, history)
        gated = self._gate(hits)
        shown = [] if gated else hits
        yield {"type": "sources", "sources": [h.as_source(n) for n, h in enumerate(shown, start=1)],
               "retrieval_ms": retrieval_ms}
        if gated:
            yield {"type": "token", "text": REFUSAL}
            yield {"type": "done", **self._result(question, REFUSAL, [], retrieval_ms, 0.0, _ms(t0), GenerationStats(), True)}
            return
        result, ttft = StreamResult(), None
        for token in self.llm.stream(build_messages(question, hits, history), result):
            if ttft is None:
                ttft = _ms(t0)
            yield {"type": "token", "text": token}
        yield {"type": "done", **self._result(question, result.text.strip(), hits, retrieval_ms, ttft, _ms(t0), result.stats, False)}
