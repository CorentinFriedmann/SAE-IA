#!/usr/bin/env python3
"""Compare les évaluations de bout en bout (eval/results/*/summary.json) : un graphique et un tableau par LLM.

    python eval/compare.py                 # toutes les évaluations trouvées
    python eval/compare.py 20261215_*      # seulement certains dossiers
"""
import json
import sys

from common import RESULTS


def main():
    patterns = sys.argv[1:] or ["*"]
    runs = []
    for pattern in patterns:
        for path in sorted(RESULTS.glob(f"{pattern}/summary.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            runs.append((path.parent.name, data["meta"], data["summary"]))
    if not runs:
        raise SystemExit("Aucune évaluation trouvée dans eval/results/")

    header = ["Évaluation", "LLM", "Bon document", "Faits présents", "Réponses complètes", "Refus à tort",
              "Hors corpus refusé", "Réponse moy. (s)", "1er mot (s)", "tokens/s"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for name, meta, s in runs:
        a, oc, lat = s.get("answerable", {}), s.get("out_of_corpus", {}), s["latency"]
        pct = lambda v: f"{v:.0%}" if isinstance(v, (int, float)) else "—"  # noqa: E731
        lines.append("| " + " | ".join([name, meta["model"], pct(a.get("source_hit")), pct(a.get("facts_recall")),
                                         pct(a.get("exact")), pct(a.get("false_refusal")), pct(oc.get("refusal_rate")),
                                         str(lat["answer_s_mean"]), str(lat.get("ttft_s_mean") or "—"),
                                         str(lat["tokens_per_s_mean"])]) + " |")
    table = "\n".join(lines) + "\n"
    (RESULTS / "comparaison_llm.md").write_text(table, encoding="utf-8")
    print(table)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [f"{m['model']}\n{n[:15]}" for n, m, _ in runs]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    metrics = [("source_hit", "Bon document"), ("facts_recall", "Faits présents"), ("exact", "Réponse complète")]
    width = 0.8 / (len(metrics) + 1)
    for j, (key, label) in enumerate(metrics):
        # NaN (pas de barre) quand un indicateur n'a pas été mesuré dans une évaluation partielle
        axes[0].bar([i + j * width for i in range(len(runs))], [s.get("answerable", {}).get(key, float("nan")) for _, _, s in runs],
                    width=width, label=label)
    axes[0].bar([i + len(metrics) * width for i in range(len(runs))],
                [s.get("out_of_corpus", {}).get("refusal_rate", float("nan")) for _, _, s in runs], width=width, label="Hors corpus refusé")
    axes[0].set_xticks([i + 1.5 * width for i in range(len(runs))], labels, fontsize=8)
    axes[0].set_ylim(0, 1)
    axes[0].set_title("Qualité des réponses")
    axes[0].legend(fontsize=8)
    axes[1].bar(labels, [s["latency"]["answer_s_mean"] for _, _, s in runs], color="#C44E52")
    axes[1].set_title("Temps de réponse moyen (s)")
    axes[2].bar(labels, [s["latency"]["tokens_per_s_mean"] for _, _, s in runs], color="#55A868")
    axes[2].set_title("Débit de génération (tokens/s)")
    for ax in axes:
        ax.grid(axis="y", alpha=0.3)
        ax.tick_params(axis="x", labelsize=8)
    fig.suptitle("Comparaison des LLM dans le pipeline RAG (CPU)")
    fig.tight_layout()
    fig.savefig(RESULTS / "comparaison_llm.png", dpi=120)
    print(f"Graphique : {RESULTS / 'comparaison_llm.png'}")


if __name__ == "__main__":
    main()
