"""Chargement des PDF/DOCX/Markdown et découpage en extraits, sur le vrai corpus."""
from collections import Counter

from app.chunking import _split_long, chunk_corpus, chunk_document
from app.loaders import Document, Section, load_corpus, load_document


def test_corpus_complet(corpus_dir):
    docs = load_corpus(corpus_dir)
    assert len(docs) == 75
    assert Counter(d.source.rsplit(".", 1)[-1] for d in docs) == {"pdf": 25, "docx": 25, "md": 25}
    for d in docs:
        assert d.title and d.category, d.source
        assert len([s for s in d.sections if s.heading != "Présentation"]) >= 2, d.source


def test_entete_institutionnel_retire(corpus_dir):
    for d in load_corpus(corpus_dir):
        assert "Université de Haute-Alsace (UHA) —" not in d.text, d.source


def test_titre_pdf_coupe_sur_deux_lignes(corpus_dir):
    doc = load_document(corpus_dir / "01_Services_Numeriques_SIRT/13_Assistance_Numerique_Ticket_Support.pdf", corpus_dir)
    assert doc.title == "Procédure de Demande d'Assistance Technique et Tickets Support"
    assert doc.sections[0].text.startswith("Plateforme UHA : https://www.assistance.numerique.uha.fr")


def test_markdown(corpus_dir):
    doc = load_document(corpus_dir / "01_Services_Numeriques_SIRT/03_Guide_Utilisation_E_Bulletin.md", corpus_dir)
    assert doc.title == "Guide Complet d'Utilisation d'E-Bulletin (IUT de Colmar)"
    assert doc.category == "Services Numériques SIRT"
    assert [s.heading for s in doc.sections][1] == "1. Présentation d'E-Bulletin"
    assert "**" not in doc.text


def test_docx_titres_et_puces(corpus_dir):
    doc = load_document(corpus_dir / "01_Services_Numeriques_SIRT/02_Activation_Gestion_Compte_UHA.docx", corpus_dir)
    assert doc.title == "Activation et Gestion du Compte Informatique UHA"
    assert "1. Création et première activation du compte numérique" in [s.heading for s in doc.sections]
    assert "- " in doc.text


def test_pdf_lignes_recollees(corpus_dir):
    doc = load_document(corpus_dir / "03_Formation_BUT_RT_Colmar/37_Programme_Semestres_S3_S4_Specialisation.pdf", corpus_dir)
    assert "10 semaines minimum entre avril et juin" in doc.text


def test_reference_repetee_dans_chaque_extrait(corpus_dir):
    doc = load_document(corpus_dir / "02_Vie_Etudiante_Administration_UHA/19_Gestion_Absences_Justificatifs_Scolarite.pdf", corpus_dir)
    chunks = chunk_document(doc)
    assert len(chunks) >= 2
    for c in chunks:
        assert "Délai réglementaire : 48 heures ouvrées" in c.body
        assert c.text.startswith(doc.title)


def test_extraits(corpus_dir):
    chunks = chunk_corpus(load_corpus(corpus_dir), size=900, overlap=150)
    assert 120 <= len(chunks) <= 300
    assert len({c.id for c in chunks}) == len(chunks)
    for c in chunks:
        assert c.body.strip()
        assert c.metadata["source"] and c.metadata["section"]
        assert len(c.body) <= 900 + 400 + 1  # contenu + ligne de référence


def test_decoupage_long_avec_recouvrement():
    phrases = [f"Phrase numéro {i} avec un peu de contenu pour remplir." for i in range(40)]
    parts = _split_long(" ".join(phrases), size=300, overlap=80)
    assert len(parts) > 3
    assert all(len(p) <= 300 for p in parts)
    assert parts[1].split("\n")[0] in parts[0]  # la 1re phrase du morceau 2 termine le morceau 1


def test_section_courte_fusionnee():
    doc = Document(source="x/test.md", title="Titre", category="Cat", sections=[
        Section("1. Court", "Peu de texte."), Section("2. Long", "Contenu " * 60)])
    chunks = chunk_document(doc)
    assert len(chunks) == 1
    assert "Peu de texte." in chunks[0].body and chunks[0].metadata["section"] == "2. Long"
