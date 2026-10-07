#!/usr/bin/env python3
"""Génère les graphiques comparatifs à partir du dernier CSV de bench.py.

    python plot.py [results/bench_xxx.csv]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RESULTS_DIR = Path(__file__).parent / "results"

METRICS = [
    ("ttft_s", "Time To First Token (s)", "chaud"),
    ("gen_tps", "Débit de génération (tokens/s)", "chaud"),
    ("ram_peak_mb", "Pic de RAM (Mo)", None),
    ("cpu_avg_pct", "Charge CPU moyenne (%)", "chaud"),
]


def main():
    csv = Path(sys.argv[1]) if len(sys.argv) > 1 else max(RESULTS_DIR.glob("bench_*.csv"))
    df = pd.read_csv(csv)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (col, title, phase) in zip(axes.flat, METRICS):
        d = df if phase is None else df[df.phase == phase]
        agg = d.groupby("model")[col].agg(["mean", "std"]).sort_values("mean")
        ax.bar(agg.index, agg["mean"], yerr=agg["std"].fillna(0), capsize=4, color="#4C72B0")
        ax.set_title(title)
        ax.grid(axis="y", alpha=.3)
        for i, v in enumerate(agg["mean"]):
            ax.text(i, v, f"{v:.1f}", ha="center", va="bottom")
    fig.suptitle("Benchmark LLM – Ollama CPU")
    fig.tight_layout()
    png = csv.with_suffix(".png")
    fig.savefig(png, dpi=120)

    cold = df[df.phase == "froid"].set_index("model")[["ttft_s", "load_s"]]
    summary = (df[df.phase == "chaud"].groupby("model")
               [["ttft_s", "gen_tps", "prompt_tps", "ram_peak_mb", "cpu_avg_pct"]].mean().round(2)
               .join(cold.rename(columns={"ttft_s": "ttft_froid_s", "load_s": "chargement_s"})))
    md = csv.with_suffix(".md")
    md.write_text(summary.to_markdown(), encoding="utf-8")
    print(summary.to_string())
    print(f"\nGraphique : {png}\nTableau : {md}")


if __name__ == "__main__":
    main()
