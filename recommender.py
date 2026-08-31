"""
Resonate — capa de recuperación semántica (Fase 1) + capa del LLM (Fase 2, aún no implementada).

Expone buscar(query, k) para usar desde app.py u otros scripts.
"""

from functools import lru_cache

import faiss
import pandas as pd
from sentence_transformers import SentenceTransformer

from build_index import EMBEDDING_MODEL, INDEX_PATH, CLEAN_DATA_PATH


@lru_cache(maxsize=1)
def _load_resources():
    """Carga perezosa (una sola vez) del modelo, el índice y el dataset limpio."""
    model = SentenceTransformer(EMBEDDING_MODEL)
    index = faiss.read_index(INDEX_PATH)
    df = pd.read_parquet(CLEAN_DATA_PATH)
    return model, index, df


def buscar(query: str, k: int = 10) -> list[dict]:
    """
    Busca las k canciones cuya letra+metadata se parecen más semánticamente a `query`.

    Devuelve una lista de dicts: {artist, song, lyrics, score}, ordenada de más a menos similar.
    """
    if not query or not query.strip():
        return []

    model, index, df = _load_resources()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    scores, indices = index.search(query_embedding, k)

    resultados = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        row = df.iloc[idx]
        resultados.append(
            {
                "artist": row["artist"],
                "song": row["song"],
                "lyrics": row["text"],
                "score": float(score),
            }
        )
    return resultados


if __name__ == "__main__":
    # Prueba rápida por línea de comandos.
    query = "canciones sobre desarraigo para un domingo lluvioso"
    for r in buscar(query, k=5):
        print(f"{r['score']:.3f}  {r['artist']} — {r['song']}")
