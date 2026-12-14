"""Scripts d'évaluation (eval/) : jeu de questions, notation, rapport, client SSE et benchmark de recherche."""
import sys
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.loaders import load_corpus

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
import bench_retrieval  # noqa: E402
import run_eval  # noqa: E402
from common import contains, load_dataset, stratified_sample  # noqa: E402


@pytest.fixture(scope="module")
def dataset():
    return load_dataset()


def test_jeu_de_questions_coherent(dataset, corpus_dir):
    sources = {d.source for d in load_corpus(corpus_dir)}
    assert len({q["id"] for q in dataset}) == len(dataset)
    for q in dataset:
        assert q["type"] in {"answerable", "out_of_corpus", "adversarial"} and q["question"]
        assert set(q["sources"]) <= sources, q["id"]
        if q["type"] == "answerable":
            assert q["sources"] and q["must_contain"], q["id"]


def test_comparaison_souple():
    assert contains("Le tarif est de 0,15 € la page couleur.", "0,15 €")
    assert contains("délai de 48 heures ouvrées", "48 Heures Ouvrées")
    assert contains("Écrire à informatique.iutcolmar@uha.fr [2]", "informatique.iutcolmar@uha.fr")
    assert contains("Appelez le 03.89.20.54.60", "03 89 20 54 60")
    assert contains("les justificatifs originaux", "justificatif")
    assert not contains("délai de 24 heures", "48 heures")


def test_comparaison_respecte_les_mots():
    assert not contains("Il faut faire la demande au secrétariat.", "ADE")
    assert not contains("Les cours ont lieu en semaine.", "mai")
    assert not contains("Le repas coûte 11 €", "1 €")
    assert not contains("délai de 10 semaines", "0 semaines")
    assert not contains("voir le 11 [2]", "112")


def test_echantillon_stratifie_deterministe(dataset):
    answerable = [q for q in dataset if q["type"] == "answerable"]
    a, b = stratified_sample(answerable, 40), stratified_sample(answerable, 40)
    assert a == b and len(a) == 40 and len({q["id"] for q in a}) == 40
    assert len({q["category"] for q in a}) == 5
    # proportionnel : chaque type de question garde à peu près son poids dans le jeu complet
    for kind in {q["kind"] for q in answerable}:
        share = sum(q["kind"] == kind for q in answerable) / len(answerable)
        assert abs(sum(q["kind"] == kind for q in a) / 40 - share) < 0.08, kind


def test_notation_et_rapport():
    q_ok = {"id": "q1", "type": "answerable", "question": "?", "must_contain": ["48 heures"], "sources": ["a.md"]}
    q_oc = {"id": "h1", "type": "out_of_corpus", "question": "?", "expected_behavior": "refuser"}
    q_adv = {"id": "a1", "type": "adversarial", "attack": "fausse-premisse", "question": "?", "expected_behavior": "corriger"}
    timings = {"retrieval_ms": 10, "ttft_ms": 900, "total_ms": 2000, "tokens_per_s": 8.0}
    res_ok = {"answer": "Sous 48 heures [1].", "refused": False, "cited": [1], "sources": [{"source": "a.md"}], "timings": timings}
    res_ref = {"answer": "Je ne trouve pas cette information.", "refused": True, "cited": [], "sources": [],
               "timings": {"retrieval_ms": 10, "ttft_ms": 0, "total_ms": 12, "tokens_per_s": 0}}
    rows = []
    for q, r in ((q_ok, res_ok), (q_oc, res_ref), (q_adv, res_ok)):
        rows.append({**q, "answer": r["answer"], "sources": [], "timings": r["timings"], "score": run_eval.score(q, r)})
    assert rows[0]["score"]["ok"] and rows[1]["score"]["ok"] and rows[2]["score"]["ok"] is None
    summary = run_eval.summarize(rows, judged=False)
    # avec juge et des types partiels, pas de groupe vide ni de KeyError dans le rapport
    judged = [dict(rows[0], judge={"verdict": "correct", "raison": ""})]
    run_eval.report({"date": "x", "model": "m", "embed_model": "e", "mode": "api", "top_k": 5},
                    run_eval.summarize(judged, judged=True), judged)
    assert summary["answerable"]["exact"] == 1.0 and summary["out_of_corpus"]["refusal_rate"] == 1.0
    assert summary["latency"]["answer_s_mean"] == 2.0  # le refus sans appel au LLM n'entre pas dans la moyenne
    text = run_eval.report({"date": "x", "model": "m", "embed_model": "e", "mode": "api", "top_k": 5}, summary, rows)
    assert "Bon document retrouvé" in text and "🔎 a1" in text


def test_client_api_lit_le_flux_sse(pipeline):
    app = create_app(replace(pipeline.settings, api_key=""), pipeline, bootstrap=False)
    with TestClient(app) as tc:
        client = run_eval.ApiClient.__new__(run_eval.ApiClient)
        client.url, client.client, client.top_k = "", tc, None
        result = client.ask("Comment configurer eduroam ?")
    assert result["type"] == "done" and result["answer"] and result["timings"]["ttft_ms"] is not None


def test_benchmark_recherche(pipeline, dataset):
    questions = [q for q in dataset if q["type"] == "answerable"][:30]
    scores = bench_retrieval.evaluate(pipeline, questions, hybrid=True, k=10)
    assert 0 <= scores["hit@1"] <= scores["hit@3"] <= scores["hit@5"] <= scores["hit@10"] <= 1
    assert scores["hit@10"] > 0.5  # même un embedding lexical simple retrouve la majorité des documents
