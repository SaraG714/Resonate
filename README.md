# Resonate 🎵

> Un recomendador de música por **lenguaje natural**: describe un *vibe* o un tema en palabras
> y el sistema te devuelve canciones **con la explicación de por qué encajan**.

Ver [RESONATE.md](RESONATE.md) para el pitch completo, la arquitectura y el plan de fases.

## Estado actual

- ✅ Fase 0 — Setup: entorno, dependencias, dataset elegido y explorado.
- ✅ Fase 1 — MVP: `build_index.py` (limpieza + embeddings + FAISS), `recommender.buscar()`, `app.py` (Streamlit).
- ⬜ Fase 2 — Capa GenAI (LLM re-rank + explicación).
- ⬜ Fase 3 — Pulido y deploy.

## Correr la demo

```bash
python build_index.py   # una vez: genera data/songs_clean.parquet y faiss_index/resonate.index
streamlit run app.py
```

## Dataset

[`vishnupriyavr/spotify-million-song-dataset`](https://huggingface.co/datasets/vishnupriyavr/spotify-million-song-dataset)
(Hugging Face Hub, CC0, sin autenticación). 57,650 canciones con `artist`, `song`, `link`, `text` (letra).
Casi 100% en inglés — ver [notebooks/01_explorar_dataset.ipynb](notebooks/01_explorar_dataset.ipynb) para el detalle
y las notas sobre el stretch goal multilingüe.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Para correr el notebook con el kernel del proyecto:

```bash
python -m ipykernel install --user --name resonate --display-name "Python 3 (Resonate)"
jupyter notebook notebooks/01_explorar_dataset.ipynb
```

## Estructura

```
resonate/
├── data/                              # dataset (no se sube; se descarga vía HF datasets)
├── notebooks/
│   └── 01_explorar_dataset.ipynb      # exploración inicial (Fase 0)
├── build_index.py                     # genera embeddings + índice FAISS (próximo paso)
├── recommender.py                     # buscar() + capa del LLM
├── app.py                             # Streamlit
├── requirements.txt
└── README.md
```
