#!/usr/bin/env python3
"""Benchmark des modèles d'embedding : qualité de la recherche, latence, temps d'indexation, mémoire.

Pour chaque modèle : indexation complète du corpus (collection dédiée), puis recherche des 264 questions
du jeu d'évaluation en mode vectoriel seul et en mode hybride (vecteurs + BM25). Une question est réussie
au rang k si l'un de ses documents sources figure parmi les k premiers extraits.

    python eval/bench_retrieval.py --models bge-m3 nomic-embed-text mxbai-embed-large paraphrase-multilingual
"""
import argparse
import csv
import json
import time
from datetime import datetime

import httpx
from common import RESULTS, load_dataset, local_settings, percentile, stratified_sample

from app.llm import OllamaChat
from app.pipeline import RagPipeline


def first_rank(hits, sources: set[str]) -> int | None:
    for rank, h in enumerate(hits, start=1):
        if h.metadata["source"] in sources:
            return rank
    return None


def loaded_size_mb(ollama: str, model: str) -> float | None:
    """Mémoire occupée par le modèle chargé dans Ollama (/api/ps)."""
    try:
        for m in httpx.get(f"{ollama}/api/ps", timeout=10).json().get("models", []):
            if m["name"].split(":")[0] == model.split(":")[0]:
                return round(m.get("size", 0) / 2**20, 1)
    except httpx.HTTPError:
        pass
    return None


def evaluate(pipeline: RagPipeline, questions: list[dict], hybrid: bool, k: int) -> dict:
    pipeline.retriever.hybrid = hybrid
    pipeline.retriever.refresh()
    ranks, latencies = [], []
    for q in questions:
        t0 = time.perf_counter()
        hits = pipeline.retriever.search(q["question"], k)
        latencies.append((time.perf_counter() - t0) * 1000)
        ranks.append(first_rank(hits, set(q["sources"])))
    n = len(questions)
    hit = lambda k_: round(sum(1 for r in ranks if r and r <= k_) / n, 4)  # noqa: E731
    return {
        "hit@1": hit(1), "hit@3": hit(3), "hit@5": hit(5), f"hit@{k}": hit(k),
        f"mrr@{k}": round(sum(1 / r for r in ranks if r) / n, 4),
        "latency_ms_mean": round(sum(latencies) / n, 1),
        "latency_ms_p95": round(percentile(latencies, 95), 1),
    }


def plot(rows: list[dict], path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    hybrid = [r for r in rows if r["mode"] == "hybride"]
    dense = {r["model"]: r for r in rows if r["mode"] == "vectoriel"}
    models = [r["model"] for r in hybrid]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    x = range(len(models))
    for offset, (label, key) in zip((-0.27, 0, 0.27), (("hit@1", "hit@1"), ("hit@3", "hit@3"), ("hit@5", "hit@5")), strict=True):
        axes[0].bar([i + offset for i in x], [r[key] for r in hybrid], width=0.27, label=label)
    axes[0].set_xticks(list(x), models, rotation=15)
    axes[0].set_ylim(0, 1)
    axes[0].set_title("Recherche hybride : bon document dans le top-k")
    axes[0].legend()
    axes[1].bar([i - 0.2 for i in x], [dense[m]["mrr@10"] for m in models], width=0.4, label="vectoriel seul")
    axes[1].bar([i + 0.2 for i in x], [r["mrr@10"] for r in hybrid], width=0.4, label="hybride (+ BM25)")
    axes[1].set_xticks(list(x), models, rotation=15)
    axes[1].set_ylim(0, 1)
    axes[1].set_title("MRR@10")
    axes[1].legend()
    axes[2].bar(models, [r["index_s"] for r in hybrid], color="#8172B3")
    axes[2].set_title("Indexation du corpus (s)")
    axes[2].tick_params(axis="x", rotation=15)
    for ax in axes:
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Benchmark des modèles d'embedding (corpus IUT de Colmar, CPU)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)


def write_results(rows: list[dict], base, k: int) -> list[str]:
    if not rows:
        return []
    with open(f"{base}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cols = ["model", "mode", "hit@1", "hit@3", "hit@5", f"mrr@{k}", "latency_ms_mean", "index_s", "dimension", "memory_mb"]
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    base.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    base.with_suffix(".json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    written = [".csv", ".md", ".json"]
    if k == 10:
        plot(rows, base.with_suffix(".png"))
        written.append(".png")
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=["bge-m3", "nomic-embed-text", "mxbai-embed-large", "paraphrase-multilingual"])
    ap.add_argument("--ollama", default="http://127.0.0.1:11434")
    ap.add_argument("--k", type=int, default=10, help="profondeur de recherche (≥ 5 ; le graphique est produit pour 10)")
    ap.add_argument("--limit", type=int, default=0, help="nombre de questions, échantillon stratifié (0 = toutes)")
    args = ap.parse_args()
    if args.k < 5:
        ap.error("--k doit valoir au moins 5 (hit@5 est calculé)")

    questions = stratified_sample([q for q in load_dataset() if q["type"] == "answerable"], args.limit)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    RESULTS.mkdir(parents=True, exist_ok=True)
    base = RESULTS / f"retrieval_{stamp}"
    rows, failed = [], []
    try:
        for model in args.models:
            print(f"\n=== {model} ===")
            try:
                settings = local_settings(ollama_url=args.ollama, embed_model=model)
                OllamaChat(args.ollama, settings.llm_model).ensure_models(model)
                pipeline = RagPipeline(settings)
                stats = pipeline.ingest()
            except Exception as exc:  # un modèle indisponible ne fait pas perdre les autres
                print(f"  ÉCHEC : {exc!r}")
                failed.append(model)
                continue
            memory = loaded_size_mb(args.ollama, model)
            print(f"  indexation : {stats['chunks']} extraits en {stats['embed_ms'] / 1000:.1f} s "
                  f"({stats['chunks_per_s']} extraits/s), dimension {stats['dimension']}, mémoire {memory} Mo")
            for mode, hybrid in (("vectoriel", False), ("hybride", True)):
                scores = evaluate(pipeline, questions, hybrid, args.k)
                rows.append({"model": model, "mode": mode, "questions": len(questions), "dimension": stats["dimension"],
                             "index_s": round(stats["embed_ms"] / 1000, 1), "chunks_per_s": stats["chunks_per_s"],
                             "memory_mb": memory, **scores})
                print(f"  {mode:<9} hit@1={scores['hit@1']:.2f} hit@3={scores['hit@3']:.2f} hit@5={scores['hit@5']:.2f} "
                      f"MRR={scores[f'mrr@{args.k}']:.3f} latence={scores['latency_ms_mean']} ms")
            write_results(rows, base, args.k)  # résultats conservés au fil de l'eau
    except KeyboardInterrupt:
        print("\nInterrompu : résultats des modèles déjà évalués conservés.")
    written = write_results(rows, base, args.k)
    if written:
        print(f"\nRésultats : {base} ({', '.join(written)})")
    if failed:
        print(f"Modèles en échec : {', '.join(failed)}")


if __name__ == "__main__":
    main()
