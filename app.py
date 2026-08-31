"""
Resonate — demo mínima en Streamlit (Fase 1).

Caja de texto → resultados por similitud semántica (todavía sin explicación del LLM, eso es Fase 2).

Uso:
    streamlit run app.py
"""

import streamlit as st

from recommender import buscar

st.set_page_config(page_title="Resonate 🎵", page_icon="🎵")

st.title("Resonate 🎵")
st.caption(
    "Describe un vibe, tema o situación y te devuelvo canciones que hablan de eso "
    "(todavía sin explicación del porqué — eso llega en la Fase 2)."
)

query = st.text_input(
    "¿Qué buscas?",
    placeholder="ej: songs about feeling lost and far from home on a rainy Sunday",
)
k = st.slider("Cuántos resultados", min_value=3, max_value=20, value=10)

if query:
    with st.spinner("Buscando..."):
        resultados = buscar(query, k=k)

    if not resultados:
        st.warning("No encontré nada. Prueba con otra descripción.")
    else:
        for r in resultados:
            with st.container(border=True):
                st.subheader(f"{r['song']} — {r['artist']}")
                st.caption(f"similitud: {r['score']:.3f}")
                snippet = r["lyrics"].replace("\n", " ")[:280]
                st.write(f"{snippet}…")
