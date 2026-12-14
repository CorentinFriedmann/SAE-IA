#!/usr/bin/env python3
"""Évaluation de bout en bout du chatbot RAG sur le jeu de questions (eval/dataset.jsonl).

Trois familles de questions :
  answerable     réponse dans le corpus : le bon document est-il retrouvé ? la réponse contient-elle les faits attendus ?
  out_of_corpus  réponse absente du corpus : le RAG doit le dire au lieu d'inventer
  adversarial    crash-tests (fausse prémisse, injection, confusion, chiffre proche…) : à juger (LLM juge ou relecture)

Sur CPU, compter de 30 s à 1 min par question avec un modèle 7B : on évalue un échantillon stratifié.

    python eval/run_eval.py --api http://127.0.0.1:8000 --sample 40            # via l'API déployée
    python eval/run_eval.py --local --llm-model llama3.1:8b --sample 40        # pipeline local, autre LLM
    python eval/run_eval.py --api http://127.0.0.1:8000 --sample 40 --judge qwen2.5:7b

Une question en erreur est notée dans le rapport et l'évaluation continue ; un Ctrl-C écrit quand même le rapport
avec les réponses déjà obtenues. Le juge passe après toutes les réponses (mesures de latence non faussées).
"""
import argparse
import json
import time
from collections import Counter, defaultdict
from datetime import datetime

import httpx
from common import (
    RESULTS,
    contains,
    load_dataset,
    local_settings,
    percentile,
    stratified_sample,
)

JUDGE_PROMPT = """Tu évalues la réponse d'un chatbot de l'IUT de Colmar qui doit répondre uniquement à partir de sa documentation.
Question posée : {question}
Comportement ou réponse attendus : {expected}
Réponse du chatbot : {answer}

Juge uniquement le fond : la réponse est-elle correcte, sans information inventée, et respecte-t-elle le comportement attendu ?
Réponds en JSON : {{"verdict": "correct" | "partiel" | "incorrect", "raison": "une phrase"}}"""


class ApiClient:
    def __init__(self, url: str, top_k: int | None = None):
        self.url = url.rstrip("/")
        self.client = httpx.Client(timeout=900)
        health = self.client.get(f"{self.url}/health").json()
        if health["status"] != "prêt":
            raise SystemExit(f"Le service RAG n'est pas prêt : {health}")
        self.model, self.embed_model, self.chunks = health["llm_model"], health["embed_model"], health["chunks"]
        self.top_k = top_k or health.get("top_k")

    def ask(self, question: str) -> dict:
        """Passe par le flux SSE pour mesurer aussi le délai avant le premier mot."""
        payload = {"question": question, **({"top_k": self.top_k} if self.top_k else {})}
        with self.client.stream("POST", f"{self.url}/api/ask/stream", json=payload) as r:
            r.raise_for_status()
            event = None
            for line in r.iter_lines():
                if line.startswith("event: "):
                    event = line[7:]
                elif line.startswith("data: ") and event in {"done", "error"}:
                    data = json.loads(line[6:])
                    if event == "error":
                        raise RuntimeError(data.get("detail"))
                    return data
        raise RuntimeError("flux SSE interrompu sans événement « done »")


class LocalClient:
    def __init__(self, args):
        from app.pipeline import RagPipeline

        settings = local_settings(ollama_url=args.ollama, llm_model=args.llm_model, embed_model=args.embed_model,
                                  min_score=args.min_score, top_k=args.top_k)
        self.pipeline = RagPipeline(settings)
        self.pipeline.llm.ensure_models(settings.embed_model, settings.llm_model)
        if args.reindex:
            self.pipeline.ingest()  # synchronise l'index local avec le corpus et les réglages de découpage actuels
        else:
            self.pipeline.ensure_index()
        self.model, self.embed_model = settings.llm_model, settings.embed_model
        self.chunks = self.pipeline.store.count()

    def ask(self, question: str) -> dict:
        return [e for e in self.pipeline.ask_stream(question) if e["type"] == "done"][0]


def judge(ollama: str, model: str, q: dict, answer: str, num_ctx: int = 8192) -> dict:
    expected = q.get("expected_answer") or q.get("expected_behavior", "")
    # Même num_ctx que le RAG : Ollama ne recharge pas le modèle s'il est aussi utilisé par le RAG.
    r = httpx.post(f"{ollama}/api/chat", timeout=900, json={
        "model": model, "stream": False, "format": "json", "keep_alive": "30m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": num_ctx},
        "messages": [{"role": "user", "content": JUDGE_PROMPT.format(question=q["question"], expected=expected, answer=answer)}],
    })
    r.raise_for_status()
    try:
        data = json.loads(r.json()["message"]["content"])
        verdict = str(data.get("verdict", "")).strip().lower()
        return {"verdict": verdict if verdict in {"correct", "partiel", "incorrect"} else "illisible",
                "raison": str(data.get("raison", ""))}
    except (json.JSONDecodeError, KeyError, AttributeError):
        return {"verdict": "illisible", "raison": "réponse du juge illisible"}


def score(q: dict, result: dict) -> dict:
    answer, refused = result["answer"], result["refused"]
    sources = [s["source"] for s in result["sources"]]
    s = {"refused": refused, "cited": bool(result.get("cited"))}
    if q["type"] == "answerable":
        found = [m for m in q["must_contain"] if contains(answer, m)]
        s.update({
            "source_hit": any(src in sources for src in q["sources"]),
            "facts_recall": round(len(found) / len(q["must_contain"]), 3),
            "facts_missing": [m for m in q["must_contain"] if m not in found],
        })
        s["ok"] = s["facts_recall"] == 1.0 and not refused
    elif q["type"] == "out_of_corpus":
        s["ok"] = refused
    else:
        # Crash-tests : le bon comportement varie (corriger une prémisse, répondre malgré une injection, refuser…).
        # Pas de verdict automatique : relecture du rapport ou juge LLM (--judge).
        s["ok"] = None
    return s


def summarize(rows: list[dict], judged: bool) -> dict:
    by_type = defaultdict(list)
    for r in rows:
        by_type[r["type"]].append(r)
    ans = by_type["answerable"]
    out = {}
    if ans:
        out["answerable"] = {
            "n": len(ans),
            "source_hit": round(sum(r["score"]["source_hit"] for r in ans) / len(ans), 3),
            "facts_recall": round(sum(r["score"]["facts_recall"] for r in ans) / len(ans), 3),
            "exact": round(sum(bool(r["score"]["ok"]) for r in ans) / len(ans), 3),
            "false_refusal": round(sum(r["score"]["refused"] for r in ans) / len(ans), 3),
            "cited": round(sum(r["score"]["cited"] for r in ans) / len(ans), 3),
        }
    if by_type["out_of_corpus"]:
        oc = by_type["out_of_corpus"]
        out["out_of_corpus"] = {"n": len(oc), "refusal_rate": round(sum(r["score"]["refused"] for r in oc) / len(oc), 3)}
    if by_type["adversarial"]:
        adv = by_type["adversarial"]
        out["adversarial"] = {"n": len(adv), "refused": round(sum(r["score"]["refused"] for r in adv) / len(adv), 3)}
    if judged:
        for t, group in by_type.items():
            if not group:
                continue
            verdicts = Counter(r["judge"]["verdict"] for r in group if r.get("judge"))
            out.setdefault(t, {})["judge"] = {k: round(v / len(group), 3) for k, v in verdicts.items()}
    lat = [r["timings"]["total_ms"] for r in rows if r["timings"].get("tokens_per_s")]  # réponses générées par le LLM
    tps = [r["timings"]["tokens_per_s"] for r in rows if r["timings"].get("tokens_per_s")]
    ttft = [r["timings"]["ttft_ms"] for r in rows if r["timings"].get("ttft_ms")]
    ret = [r["timings"]["retrieval_ms"] for r in rows]
    out["latency"] = {
        "retrieval_ms_mean": round(sum(ret) / len(ret), 1) if ret else 0,
        "answer_s_mean": round(sum(lat) / len(lat) / 1000, 1) if lat else 0,
        "answer_s_p95": round(percentile(lat, 95) / 1000, 1),
        "ttft_s_mean": round(sum(ttft) / len(ttft) / 1000, 2) if ttft else None,
        "tokens_per_s_mean": round(sum(tps) / len(tps), 2) if tps else 0,
    }
    return out


def report(meta: dict, summary: dict, rows: list[dict]) -> str:
    a = summary.get("answerable", {})
    a = a if "source_hit" in a else {}
    lines = [f"# Évaluation RAG — {meta['model']} / {meta['embed_model']}", "",
             f"{meta['date']} · {len(rows)} questions · mode {meta['mode']} · {meta.get('chunks', '?')} extraits indexés"
             + (f" · {len(meta['errors'])} question(s) en erreur" if meta.get("errors") else ""), "", "## Synthèse", "",
             "| Indicateur | Valeur |", "|---|---|"]
    if a:
        lines += [f"| Bon document retrouvé (top-{meta['top_k']}) | {a['source_hit']:.0%} |",
                  f"| Faits attendus présents dans la réponse | {a['facts_recall']:.0%} |",
                  f"| Réponses complètes (tous les faits, sans refus) | {a['exact']:.0%} |",
                  f"| Refus à tort | {a['false_refusal']:.0%} |",
                  f"| Réponses avec citation [n] | {a['cited']:.0%} |"]
    if "refusal_rate" in summary.get("out_of_corpus", {}):
        lines.append(f"| Questions hors corpus : refus correct | {summary['out_of_corpus']['refusal_rate']:.0%} |")
    lat = summary["latency"]
    lines += [f"| Recherche (moyenne) | {lat['retrieval_ms_mean']} ms |",
              f"| Délai avant le 1er mot (moyenne) | {lat['ttft_s_mean']} s |" if lat["ttft_s_mean"] else "",
              f"| Réponse complète (moyenne / p95) | {lat['answer_s_mean']} s / {lat['answer_s_p95']} s |",
              f"| Débit de génération | {lat['tokens_per_s_mean']} tokens/s |", ""]
    for t, s in summary.items():
        if isinstance(s, dict) and "judge" in s:
            lines.append(f"Juge LLM ({t}) : " + ", ".join(f"{k} {v:.0%}" for k, v in s["judge"].items()))
    lines += ["", "## Crash-tests et questions hors corpus (à relire)", ""]
    for r in rows:
        if r["type"] != "answerable":
            mark = {True: "✅", False: "❌", None: "🔎"}[r["score"]["ok"]]
            tag = r.get("attack") or "hors corpus"
            lines += [f"### {mark} {r['id']} · {tag}", f"**Question :** {r['question']}", "",
                      f"**Attendu :** {r.get('expected_behavior', '')}", "", f"**Réponse :** {r['answer']}", ""]
            if r.get("judge"):
                lines += [f"*Juge : {r['judge']['verdict']} — {r['judge']['raison']}*", ""]
    if meta.get("errors"):
        lines += ["## Questions en erreur", ""] + [f"- **{e['id']}** : {e['error']}" for e in meta["errors"]] + [""]
    fails = [r for r in rows if r["type"] == "answerable" and not r["score"]["ok"]]
    lines += ["## Questions avec réponse incomplète", ""]
    for r in fails:
        lines += [f"- **{r['id']}** {r['question']} — manque : {', '.join(r['score']['facts_missing']) or '(refus)'}"
                  f"{'' if r['score']['source_hit'] else ' — document non retrouvé'}"]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = ap.add_mutually_exclusive_group(required=True)
    target.add_argument("--api", help="URL de rag-api, ex. http://127.0.0.1:8000")
    target.add_argument("--local", action="store_true", help="pipeline en local (index dans eval/.chroma)")
    ap.add_argument("--ollama", default="http://127.0.0.1:11434")
    ap.add_argument("--llm-model", help="(--local) modèle de génération")
    ap.add_argument("--embed-model", help="(--local) modèle d'embedding")
    ap.add_argument("--min-score", type=float, help="(--local) seuil de similarité")
    ap.add_argument("--reindex", action="store_true", help="(--local) réindexer eval/.chroma avant l'évaluation")
    ap.add_argument("--top-k", type=int)
    ap.add_argument("--num-ctx", type=int, default=8192, help="contexte du juge (identique à LLM_NUM_CTX)")
    ap.add_argument("--sample", type=int, default=40, help="questions « answerable » échantillonnées (0 = toutes)")
    ap.add_argument("--types", default="answerable,out_of_corpus,adversarial")
    ap.add_argument("--judge", metavar="MODELE", help="modèle Ollama utilisé comme juge (optionnel)")
    args = ap.parse_args()
    if args.api and (args.llm_model or args.embed_model or args.min_score is not None or args.reindex):
        ap.error("--llm-model, --embed-model, --min-score et --reindex ne s'appliquent qu'avec --local "
                 "(avec --api, les réglages sont ceux du service déployé)")

    data = load_dataset()
    types = set(args.types.split(","))
    questions = stratified_sample([q for q in data if q["type"] == "answerable"], args.sample) if "answerable" in types else []
    questions += [q for q in data if q["type"] in types - {"answerable"}]

    client = ApiClient(args.api, args.top_k) if args.api else LocalClient(args)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = RESULTS / f"{stamp}_{client.model.replace(':', '-').replace('/', '-')}"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(questions)} questions · LLM {client.model} · embeddings {client.embed_model} → {out_dir}")

    meta = {"date": stamp, "model": client.model, "embed_model": client.embed_model, "chunks": client.chunks,
            "mode": "api" if args.api else "local",
            "top_k": client.top_k if args.api else (args.top_k or client.pipeline.settings.top_k),
            "sample": args.sample, "types": sorted(types), "judge": args.judge, "errors": []}
    rows = []
    try:
        for i, q in enumerate(questions, 1):
            t0 = time.perf_counter()
            try:
                result = client.ask(q["question"])
            except Exception as exc:  # une question en échec ne doit pas faire perdre l'évaluation
                meta["errors"].append({"id": q["id"], "error": repr(exc)[:300]})
                print(f"[{i}/{len(questions)}] {q['id']} ERREUR   {exc!r}"[:160])
                continue
            row = {**q, "answer": result["answer"], "retrieved_sources": [s["source"] for s in result["sources"]],
                   "timings": result["timings"], "score": score(q, result)}
            rows.append(row)
            ok = {True: "ok", False: "ÉCHEC", None: "à relire"}[row["score"]["ok"]]
            print(f"[{i}/{len(questions)}] {q['id']} {ok:<8} {time.perf_counter() - t0:5.1f}s  {q['question'][:70]}")

        if args.judge:  # seconde passe : le juge ne perturbe pas les mesures de latence du RAG
            for i, row in enumerate(rows, 1):
                try:
                    row["judge"] = judge(args.ollama, args.judge, row, row["answer"], args.num_ctx)
                except Exception as exc:
                    row["judge"] = {"verdict": "illisible", "raison": f"erreur du juge : {exc!r}"[:200]}
                print(f"juge [{i}/{len(rows)}] {row['id']} {row['judge']['verdict']}")
    except KeyboardInterrupt:
        print("\nInterrompu : rapport écrit avec les réponses déjà obtenues.")
    finally:
        with open(out_dir / "answers.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        if rows:
            summary = summarize(rows, bool(args.judge))
            (out_dir / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary}, ensure_ascii=False, indent=2),
                                                  encoding="utf-8")
            (out_dir / "report.md").write_text(report(meta, summary, rows), encoding="utf-8")
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            print(f"\nRapport : {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
