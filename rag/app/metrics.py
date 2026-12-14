"""Métriques Prometheus exposées sur /metrics."""
from prometheus_client import Counter, Gauge, Histogram

REQUESTS = Counter("rag_requests_total", "Questions traitées", ["endpoint", "outcome"])
REFUSALS = Counter("rag_refusals_total", "Réponses « information introuvable »")
RETRIEVAL = Histogram("rag_retrieval_seconds", "Durée de la recherche d'extraits",
                      buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5))
TTFT = Histogram("rag_ttft_seconds", "Délai avant le premier token",
                 buckets=(0.25, 0.5, 1, 2, 4, 8, 15, 30, 60))
TOTAL = Histogram("rag_answer_seconds", "Durée totale d'une réponse",
                  buckets=(0.5, 1, 2, 5, 10, 20, 40, 60, 120, 300))
TOKENS_PER_S = Histogram("rag_generation_tokens_per_second", "Débit de génération du LLM",
                         buckets=(1, 2, 4, 6, 8, 10, 15, 20, 30, 50))
INDEX_CHUNKS = Gauge("rag_index_chunks", "Nombre d'extraits indexés")


def observe(result: dict, endpoint: str):
    t = result.get("timings", {})
    REQUESTS.labels(endpoint=endpoint, outcome="refus" if result.get("refused") else "reponse").inc()
    if result.get("refused"):
        REFUSALS.inc()
    if t.get("retrieval_ms") is not None:
        RETRIEVAL.observe(t["retrieval_ms"] / 1000)
    if t.get("ttft_ms"):
        TTFT.observe(t["ttft_ms"] / 1000)
    if t.get("total_ms") is not None:
        TOTAL.observe(t["total_ms"] / 1000)
    if t.get("tokens_per_s"):
        TOKENS_PER_S.observe(t["tokens_per_s"])
