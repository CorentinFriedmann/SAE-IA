"""Normalisation de texte partagée (comparaisons insensibles à la casse et aux accents)."""
import re
import unicodedata


def fold(text: str) -> str:
    """Minuscules sans accents, pour les comparaisons lexicales."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def squash(text: str) -> str:
    """Lettres et chiffres seulement, sans accents : sert à comparer deux libellés mis en page différemment."""
    return re.sub(r"[^a-z0-9]", "", fold(text))
