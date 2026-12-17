# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///

"""Compare two UTF-8 text files using character and embedding similarity."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

from rapidfuzz.distance import Levenshtein


def levenshtein_sim(a, b):
    length = max(len(a), len(b))
    return 1 - Levenshtein.distance(a, b) / length if length else 1.0


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")


def cosine_sim(a, b):
    x, y = _model().encode([a, b], normalize_embeddings=True, show_progress_bar=False)
    return float(x @ y)


def cosine_dist(a, b):
    return 1 - cosine_sim(a, b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file_a", type=Path)
    parser.add_argument("file_b", type=Path)
    args = parser.parse_args()
    a = args.file_a.read_text(encoding="utf-8-sig")
    b = args.file_b.read_text(encoding="utf-8-sig")
    similarity = cosine_sim(a, b)
    print(json.dumps({
        "levenshtein_sim": levenshtein_sim(a, b),
        "cosine_sim": similarity,
        "cosine_dist": 1 - similarity,
    }))


if __name__ == "__main__":
    main()
