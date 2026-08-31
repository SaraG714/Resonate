"""
Resonate — Fase 1: construye el índice de búsqueda semántica.

Se corre UNA VEZ (offline):
  1. Descarga el dataset de letras desde Hugging Face Hub.
  2. Limpia (quita duplicados y letras vacías/muy cortas).
  3. Genera un embedding por canción (artista + título + letra) con sentence-transformers.
  4. Construye un índice FAISS (similitud coseno vía producto interno + vectores normalizados).
  5. Guarda en disco: el índice FAISS y el dataframe limpio (mismo orden que el índice).

Uso:
    python build_index.py
"""

import pandas as pd
import faiss
from datasets import load_dataset
from sentence_transformers import SentenceTransformer

DATASET_NAME = "vishnupriyavr/spotify-million-song-dataset"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

DATA_DIR = "data"
INDEX_DIR = "faiss_index"
CLEAN_DATA_PATH = f"{DATA_DIR}/songs_clean.parquet"
INDEX_PATH = f"{INDEX_DIR}/resonate.index"


def load_and_clean() -> pd.DataFrame:
    print(f"Cargando dataset '{DATASET_NAME}' desde Hugging Face Hub...")
    ds = load_dataset(DATASET_NAME)
    df = ds["train"].to_pandas()
    n_original = len(df)

    # Quitar duplicados exactos (mismo artista + canción)
    df = df.drop_duplicates(subset=["artist", "song"]).reset_index(drop=True)

    # Quitar letras vacías o demasiado cortas para decir algo
    df = df[df["text"].str.len() >= 20].reset_index(drop=True)

    # Normalizar saltos de línea que trae Genius (\r\n -> \n) y espacios extra
    df["text"] = df["text"].str.replace("\r\n", "\n").str.strip()

    print(f"Filas originales: {n_original} → tras limpieza: {len(df)}")
    return df


def build_embedding_text(df: pd.DataFrame) -> list[str]:
    # artista + título + letra: así la búsqueda también puede matchear por nombre/artista,
    # no solo por el contenido de la letra.
    return (df["artist"] + " - " + df["song"] + "\n" + df["text"]).tolist()


def main():
    import os

    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(INDEX_DIR, exist_ok=True)

    df = load_and_clean()

    print(f"Cargando modelo de embeddings '{EMBEDDING_MODEL}'...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    texts = build_embedding_text(df)
    print(f"Generando embeddings para {len(texts)} canciones (esto puede tardar unos minutos)...")
    embeddings = model.encode(
        texts,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,  # para usar producto interno como similitud coseno
    )

    dim = embeddings.shape[1]
    print(f"Construyendo índice FAISS (dim={dim}, similitud coseno)...")
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)
    df.to_parquet(CLEAN_DATA_PATH, index=False)

    print(f"\nListo:")
    print(f"  - Índice FAISS  → {INDEX_PATH} ({index.ntotal} vectores)")
    print(f"  - Dataset limpio → {CLEAN_DATA_PATH} ({len(df)} canciones)")


if __name__ == "__main__":
    main()
