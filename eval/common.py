"""Outils partagés par les scripts d'évaluation : chargement du jeu de questions, pipeline local, comparaisons."""
import json
import random
import re
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "rag"))

from app.config import Settings  # noqa: E402
from app.textutils import fold, squash  # noqa: E402

DATASET = ROOT / "eval" / "dataset.jsonl"
RESULTS = ROOT / "eval" / "results"
CORPUS = ROOT / "data" / "corpus"
LOCAL_CHROMA = ROOT / "eval" / ".chroma"


def load_dataset(path: Path = DATASET) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def stratified_sample(rows: list[dict], n: int, seed: int = 42) -> list[dict]:
    """Échantillon déterministe, proportionnel à la taille de chaque strate (catégorie × type de question) :
    les indicateurs globaux restent représentatifs du jeu complet."""
    if n <= 0 or n >= len(rows):
        return rows
    groups = defaultdict(list)
    for r in rows:
        groups[(r.get("category"), r.get("kind"))].append(r)
    rng = random.Random(seed)  # noqa: S311 - échantillonnage reproductible, pas de cryptographie
    keys = sorted(groups, key=str)
    for k in keys:
        rng.shuffle(groups[k])
    exact = {k: n * len(groups[k]) / len(rows) for k in keys}
    quota = {k: int(exact[k]) for k in keys}
    for k in sorted(keys, key=lambda k: exact[k] - quota[k], reverse=True)[:n - sum(quota.values())]:
        quota[k] += 1  # plus forts restes
    picked = [r for k in keys for r in groups[k][:quota[k]]]
    return sorted(picked, key=lambda r: r["id"])


def _norm(text: str) -> str:
    text = fold(text).replace("’", "'").replace(" ", " ").replace(" ", " ")
    text = re.sub(r"\s+([:;!?%€])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


CITATION = re.compile(r"\[\d{1,2}\]")


def _digits(text: str) -> str:
    return re.sub(r"(?<=\d)[\s.\-](?=\d)", "", text)


def contains(answer: str, expected: str) -> bool:
    """Présence d'une chaîne attendue, insensible à la casse, aux accents et aux espaces, en respectant les
    frontières de mots (« ADE » n'est pas trouvé dans « demande », ni « 1 € » dans « 11 € »)."""
    a, n = _norm(CITATION.sub(" ", answer)), _norm(expected)
    if not n:
        return False
    before = r"(?<![a-z0-9])" if n[0].isalnum() else ""
    after = r"(?![a-z0-9])" if n[-1].isalnum() and (len(squash(n)) <= 4 or n[-1].isdigit()) else ""
    if re.search(before + re.escape(n) + after, a):
        return True
    if sum(c.isdigit() for c in n) >= 6:  # numéros de téléphone : « 03 89 20 54 60 » = « 03.89.20.54.60 »
        return re.search(r"(?<!\d)" + re.escape(_digits(n)) + r"(?!\d)", _digits(a)) is not None
    return False


def local_settings(**overrides) -> Settings:
    base = replace(Settings(), corpus_dir=CORPUS, chroma_host="", chroma_path=str(LOCAL_CHROMA), auto_pull=False)
    return replace(base, **{k: v for k, v in overrides.items() if v is not None})


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    values = sorted(values)
    i = min(len(values) - 1, max(0, round(p / 100 * (len(values) - 1))))
    return values[i]
