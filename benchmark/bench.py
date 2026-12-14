#!/usr/bin/env python3
"""Benchmark des modèles Ollama : TTFT, débit, RAM et CPU.

À lancer sur la VM (pour pouvoir mesurer les processus Ollama) :
    python bench.py --models llama3.1:8b mistral:7b-instruct phi3:mini --runs 3
"""
import argparse
import csv
import json
import threading
import time
from datetime import datetime
from pathlib import Path

import psutil
import requests

PROMPTS = {
    "court": "Explique en une phrase ce qu'est un conteneur Docker.",
    "moyen": "Rédige un paragraphe expliquant la différence entre une machine virtuelle et un conteneur.",
    "raisonnement": "Un étudiant a 3 UE avec les notes 12 (coef 2), 8 (coef 3) et 15 (coef 1). "
                    "Calcule sa moyenne pondérée en détaillant les étapes.",
}
RESULTS_DIR = Path(__file__).parent / "results"


class ResourceSampler(threading.Thread):
    """Échantillonne RAM (RSS) et CPU des processus Ollama de l'hôte."""

    def __init__(self, interval=0.25):
        super().__init__(daemon=True)
        self.interval = interval
        self.ram_mb, self.cpu_pct = [], []
        self._halt = threading.Event()

    @staticmethod
    def _procs():
        return [p for p in psutil.process_iter(["name", "cmdline"])
                if "ollama" in (p.info["name"] or "") or
                any("ollama" in c for c in (p.info["cmdline"] or []))]

    def run(self):
        procs = self._procs()
        for p in procs:
            p.cpu_percent(None)
        while not self._halt.is_set():
            time.sleep(self.interval)
            procs = procs + [p for p in self._procs() if p not in procs]
            ram = cpu = 0.0
            for p in procs:
                try:
                    ram += p.memory_info().rss / 2**20
                    cpu += p.cpu_percent(None)
                except psutil.NoSuchProcess:
                    pass
            self.ram_mb.append(ram)
            # cpu_percent est cumulé sur les coeurs -> normalisation en % de la machine
            self.cpu_pct.append(cpu / psutil.cpu_count())

    def stop(self):
        self._halt.set()
        self.join()


def unload(host, model):
    requests.post(f"{host}/api/generate", json={"model": model, "keep_alive": 0}, timeout=60)


def run_once(host, model, prompt, num_predict=1024):
    sampler = ResourceSampler()
    sampler.start()
    t0 = time.perf_counter()
    ttft, final = None, {}
    # num_predict borne la génération : à temperature 0, phi3:mini peut boucler sans fin
    with requests.post(f"{host}/api/generate",
                       json={"model": model, "prompt": prompt, "stream": True,
                             "options": {"temperature": 0, "seed": 42, "num_predict": num_predict}},
                       stream=True, timeout=600) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            chunk = json.loads(line)
            if ttft is None and chunk.get("response"):
                ttft = time.perf_counter() - t0
            if chunk.get("done"):
                final = chunk
    total = time.perf_counter() - t0
    sampler.stop()
    ns = 1e9
    return {
        "ttft_s": round(ttft or total, 3),
        "total_s": round(total, 3),
        "load_s": round(final.get("load_duration", 0) / ns, 3),
        "prompt_tokens": final.get("prompt_eval_count", 0),
        "prompt_tps": round(final.get("prompt_eval_count", 0) / (final.get("prompt_eval_duration", 1) / ns), 2),
        "gen_tokens": final.get("eval_count", 0),
        "gen_tps": round(final.get("eval_count", 0) / (final.get("eval_duration", 1) / ns), 2),
        "ram_peak_mb": round(max(sampler.ram_mb, default=0)),
        "cpu_avg_pct": round(sum(sampler.cpu_pct) / max(len(sampler.cpu_pct), 1), 1),
        "cpu_peak_pct": round(max(sampler.cpu_pct, default=0), 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--models", nargs="+", default=["llama3.1:8b", "mistral:7b-instruct", "phi3:mini"])
    ap.add_argument("--runs", type=int, default=3, help="exécutions à chaud par prompt")
    ap.add_argument("--num-predict", type=int, default=1024, help="tokens générés au maximum par réponse")
    args = ap.parse_args()

    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / f"bench_{datetime.now():%Y%m%d_%H%M%S}.csv"
    rows = []
    for model in args.models:
        print(f"\n=== {model} ===")
        unload(args.host, model)
        time.sleep(2)
        # 1re exécution = démarrage à froid (inclut le chargement du modèle en RAM)
        for i, (pname, prompt) in enumerate(PROMPTS.items()):
            for run in range(args.runs + (1 if i == 0 else 0)):
                phase = "froid" if i == 0 and run == 0 else "chaud"
                res = run_once(args.host, model, prompt, args.num_predict)
                row = {"model": model, "prompt": pname, "phase": phase, "run": run, **res}
                rows.append(row)
                print(f"  [{phase}] {pname:<12} TTFT={res['ttft_s']}s  {res['gen_tps']} tok/s  "
                      f"RAM={res['ram_peak_mb']}Mo  CPU={res['cpu_avg_pct']}%")
        unload(args.host, model)

    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"\nRésultats : {out}")
    print(f"Machine : {psutil.cpu_count(logical=False)} coeurs physiques / "
          f"{psutil.cpu_count()} logiques, {psutil.virtual_memory().total / 2**30:.0f} Go RAM")


if __name__ == "__main__":
    main()
