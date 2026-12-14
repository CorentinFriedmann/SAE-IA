"""Recherche hybride, prompt et pipeline (embeddings lexicaux et faux LLM)."""
from collections import Counter
from dataclasses import replace

from app.embeddings import _prefixes
from app.pipeline import cited_refs
from app.prompts import REFUSAL, SYSTEM_PROMPT, build_messages, is_refusal
from app.retriever import tokenize


def test_tokenize_sans_accents_ni_mots_vides():
    assert tokenize("Où déposer les justificatifs d'absence ?") == ["deposer", "justificatif", "absence"]


def test_prefixes_embeddings():
    assert _prefixes("nomic-embed-text:latest") == ("search_query: ", "search_document: ")
    assert _prefixes("snowflake-arctic-embed2") == ("query: ", "")
    assert _prefixes("bge-m3") == ("", "")


def test_recherche_trouve_le_bon_document(pipeline):
    hits, _ = pipeline.retrieve("Paramètres PEAP MSCHAPv2 pour le Wi-Fi eduroam")
    assert hits[0].metadata["source"] == "01_Services_Numeriques_SIRT/04_Connexion_Wifi_Eduroam_UHA.pdf"


def test_recherche_sigle(pipeline):
    hits, _ = pipeline.retrieve("CVEC")
    assert any("CVEC" in h.metadata["source"] for h in hits[:3])


def test_au_plus_deux_extraits_par_document(pipeline):
    hits, _ = pipeline.retrieve("stage BUT 2 durée semaines convention", k=8)
    assert max(Counter(h.metadata["source"] for h in hits).values()) <= 2


def test_question_de_suivi_utilise_l_historique(pipeline):
    history = [{"role": "user", "content": "Comment configurer le Wi-Fi eduroam ?"},
               {"role": "assistant", "content": "…"}]
    assert pipeline._search_query("Et sur Android ?", history) == "Comment configurer le Wi-Fi eduroam ? Et sur Android ?"
    # Une question courte mais complète sur un autre sujet n'hérite pas de la précédente.
    assert pipeline._search_query("Combien coûte une impression couleur ?", history) == "Combien coûte une impression couleur ?"


def test_relances_enchainees_gardent_le_sujet(pipeline):
    history = [{"role": "user", "content": "Horaires de la BU ?"}, {"role": "assistant", "content": "…"},
               {"role": "user", "content": "et le samedi ?"}, {"role": "assistant", "content": "…"}]
    assert pipeline._search_query("et combien de livres ?", history) == "Horaires de la BU ? et combien de livres ?"


def test_prompt_contient_extraits_numerotes(pipeline):
    hits, _ = pipeline.retrieve("impression couleur prix")
    messages = build_messages("Combien coûte une impression couleur ?", hits)
    assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}
    user = messages[-1]["content"]
    assert "[1] " in user and "Source : " in user and user.endswith("Question : Combien coûte une impression couleur ?")


def test_historique_limite():
    history = [{"role": "user", "content": f"q{i}"} for i in range(10)] + [{"role": "system", "content": "pirate"}]
    messages = build_messages("question", [], history)
    assert len(messages) == 1 + 4 + 1  # système + 4 derniers tours + question
    assert all(m["content"] != "pirate" for m in messages)
    assert "(aucun extrait pertinent trouvé)" in messages[-1]["content"]


def test_detection_refus():
    assert is_refusal(REFUSAL)
    assert is_refusal(f"« {REFUSAL} » Contactez le SIRT.")
    assert is_refusal("Je ne trouve pas cette information dans les extraits fournis.")
    assert is_refusal("La documentation ne fournit pas ce numéro de téléphone.")
    assert not is_refusal("Le délai est de 48 heures ouvrées [1].")


def test_reponses_citees_ne_sont_pas_des_refus():
    for answer in ("Votre mot de passe ne contient pas votre nom : il doit comporter au moins 12 caractères [1].",
                   "Aucune information confidentielle ne doit être transmise par courriel [2].",
                   "Le délai est de 48 heures ouvrées [1]. Le coût n'est pas mentionné dans les extraits.",
                   "Oui, la CVEC est obligatoire [1]. En revanche, je ne trouve pas d'information sur un paiement en plusieurs fois.",
                   "Le parcours IOM n'est pas mentionné : les trois parcours de Colmar sont CYBER, ADMINCLOUD et SÉCU-ROM [1]."):
        assert not is_refusal(answer), answer


def test_citations():
    assert cited_refs("Voir [1] et [3][2], pas [9].", 5) == [1, 2, 3]


def test_ask(pipeline):
    result = pipeline.ask("Comment se connecter au Wi-Fi eduroam ?")
    assert result["answer"].endswith("[1].")
    assert result["cited"] == [1]
    assert not result["refused"]
    assert len(result["sources"]) == 5 and result["sources"][0]["ref"] == 1
    assert set(result["timings"]) >= {"retrieval_ms", "total_ms", "tokens_per_s"}
    assert len(pipeline.llm.calls) == 1


def test_seuil_de_pertinence_refuse_sans_appeler_le_llm(pipeline):
    pipeline.settings = replace(pipeline.settings, min_score=0.99)
    result = pipeline.ask("Quelle est la meilleure recette de choucroute ?")
    assert result["refused"] and result["answer"] == REFUSAL and result["sources"] == []
    assert pipeline.llm.calls == []


def test_flux(pipeline):
    events = list(pipeline.ask_stream("Combien coûte une impression couleur ?"))
    assert events[0]["type"] == "sources" and len(events[0]["sources"]) == 5
    assert {e["type"] for e in events[1:-1]} == {"token"}
    done = events[-1]
    assert done["type"] == "done" and done["answer"] == pipeline.llm.answer
    assert "".join(e["text"] for e in events[1:-1]).strip() == done["answer"]
    assert done["timings"]["ttft_ms"] is not None


def test_reindexation_idempotente(pipeline):
    before = pipeline.store.count()
    stats = pipeline.ingest()
    assert stats["documents"] == 75 and stats["chunks"] == before == pipeline.store.count()
    assert stats["removed_chunks"] == 0


def test_reindexation_retire_les_extraits_obsoletes(pipeline):
    from app.chunking import Chunk

    ghost = Chunk(id="fantome", text="document supprimé", body="document supprimé",
                  metadata={"source": "x/supprime.md", "title": "x", "category": "x", "section": "x", "page": 0,
                            "chunk_index": 0, "doc_id": "x", "format": "md"})
    pipeline.store.add([ghost], pipeline.embedder.embed_documents([ghost.text]))
    assert pipeline.ingest()["removed_chunks"] == 1
    assert "fantome" not in {d["id"] for d in pipeline.store.all()}


def test_collection_recreee_par_un_autre_processus(pipeline):
    """Si la collection est supprimée puis recréée ailleurs (nouvel identifiant), le service la rouvre."""
    other = pipeline.store.client
    other.delete_collection(pipeline.store.name)
    other.get_or_create_collection(pipeline.store.name, metadata={"hnsw:space": "cosine"}, embedding_function=None)
    assert pipeline.store.count() == 0
    pipeline.ingest()
    hits, _ = pipeline.retrieve("eduroam PEAP")
    assert hits and pipeline.store.count() > 100
