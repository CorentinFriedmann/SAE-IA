"""Indexation du corpus en ligne de commande.

    python -m app.ingest              # (ré)indexe le corpus : ajoute, met à jour et retire les extraits obsolètes
    python -m app.ingest --dry-run    # affiche le découpage sans calculer d'embeddings

La collection n'est jamais vidée : l'API peut continuer à répondre pendant l'indexation.
"""
import argparse
import json
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

from .chunking import chunk_corpus
from .config import get_settings
from .loaders import load_corpus


def main(argv=None):
    settings = get_settings()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=settings.corpus_dir)
    ap.add_argument("--dry-run", action="store_true", help="découpe le corpus sans l'indexer")
    args = ap.parse_args(argv)

    if args.dry_run:
        docs = load_corpus(args.corpus)
        chunks = chunk_corpus(docs, settings.chunk_size, settings.chunk_overlap)
        sizes = sorted(len(c.body) for c in chunks)
        print(json.dumps({
            "documents": len(docs),
            "formats": dict(Counter(d.source.rsplit(".", 1)[-1] for d in docs)),
            "categories": dict(Counter(d.category for d in docs)),
            "chunks": len(chunks),
            "chunk_chars": {"min": sizes[0], "median": sizes[len(sizes) // 2], "max": sizes[-1]} if sizes else {},
        }, ensure_ascii=False, indent=2))
        return 0

    # Import tardif : ChromaDB et les clients Ollama ne sont chargés que pour une vraie indexation.
    from .pipeline import RagPipeline

    settings = replace(settings, corpus_dir=args.corpus)
    stats = RagPipeline(settings).ingest()
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
