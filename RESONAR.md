# Resonar 🎵 (nombre provisional — cámbialo si quieres)

> Un recomendador de música por **lenguaje natural**: describe un *vibe* o un tema en palabras
> ("canciones sobre desarraigo para un domingo lluvioso") y el sistema te devuelve temas
> **con la explicación de por qué encajan** — no una lista pelada.

Proyecto de portafolio de **GenAI aplicado a música**. Toca el stack real de IA generativa
(embeddings + búsqueda vectorial + un LLM que razona y explica) y se despliega como demo
clicable. Pensado para construirse en incrementos: un MVP mostrable en un fin de semana,
y pulido semana a semana.

---

## 🎯 Qué hace (esto es también el pitch del README)

1. El usuario escribe una descripción en lenguaje natural (mood, tema, situación, referencia).
2. El sistema busca, entre miles de canciones, las que **temáticamente** más se parecen a lo pedido
   (usando las letras, no solo el título o el género).
3. Un LLM toma las candidatas, las reordena/filtra según el pedido, y **escribe por qué cada una encaja**.
4. Devuelve una lista corta, explicada, en el idioma del usuario.

El gancho: recomienda por **de qué habla la canción**, no solo por cómo suena. Eso lo hace
distinto del recomendador clásico y difícil de lograr sin GenAI.

---

## 💡 Por qué este proyecto (lo que le demuestra a un reclutador/founder)

- **GenAI de verdad**, no "llamé a una API y ya": pipeline completo de RAG
  (retrieval-augmented generation) — indexación semántica + recuperación + generación.
- **End-to-end y desplegado**: no es un notebook, es algo que se abre y se usa.
- **Construye sobre lo que ya sé**: vengo de clasificación de texto con scikit-learn y
  deep learning; los embeddings son el paso natural siguiente.
- **Original**: no es el enésimo "análisis de sentimiento de reseñas".
- **Multilingüe** (stretch): puedo mezclar canciones en inglés, español y francés — algo
  que a mí me sale natural y que casi nadie hace.

---

## 🏗️ Cómo funciona (arquitectura)

```
  Query del usuario (texto libre)
            │
            ▼
   [ Embedding de la query ]  ── sentence-transformers
            │
            ▼
   [ Búsqueda vectorial top-k ] ── FAISS / Chroma  (índice de canciones)
            │
            ▼
   [ Candidatas: N canciones + letras + metadata ]
            │
            ▼
   [ LLM: re-rank + explicación ] ── Mistral / Groq / OpenAI
            │
            ▼
   Respuesta final: lista corta explicada
```

**Offline (una vez):** cargar dataset → generar embedding de cada canción (letra + metadata)
→ guardar el índice vectorial.
**Online (cada query):** embeber la query → recuperar candidatas → pasarlas al LLM → responder.

---

## 🧰 Stack

| Pieza              | Herramienta sugerida                    | Notas |
|--------------------|-----------------------------------------|-------|
| Datos              | pandas                                  | manipular el dataset |
| Embeddings         | `sentence-transformers` (`all-MiniLM-L6-v2` para empezar) | local, gratis, rápido |
| Índice vectorial   | `faiss-cpu` (o `chromadb` si prefieres API amigable) | FAISS es liviano y se ve pro |
| LLM                | Mistral API / Groq (free tier) / OpenAI `gpt-4o-mini` | ver nota de costos abajo |
| UI                 | Streamlit (o Gradio)                    | demo clicable en minutos |
| Deploy             | **Hugging Face Spaces** (gratis)        | hosting sin tarjeta |

**Nota de costos (importante, budget):**
- Embeddings y búsqueda son **100% locales y gratis**.
- El único costo posible es el LLM. Opciones:
  - **Groq** — free tier generoso, corre Llama muy rápido → $0.
  - **Mistral** — tiene tier de prueba; encaja bien estando en Francia (buen tema de conversación 😉).
  - **OpenAI `gpt-4o-mini`** — baratísimo por token, pero pide tarjeta.
- Empieza con la opción gratis; el diseño no cambia si luego cambias de proveedor.

---

## 📊 Datos — LEER ESTO ANTES DE EMPEZAR

⚠️ **NO uses los endpoints de Spotify de audio-features / recommendations / related-artists.**
Spotify los deprecó para apps nuevas (nov 2024) y devuelven 403. No construyas nada sobre eso.
Búsqueda y lookup de tracks sí siguen vivos, pero *solo* los usarías para cosas cosméticas
(carátula, link), nunca para la lógica de recomendación.

**Fuente recomendada (robusta y reproducible): un dataset estático de letras.**
- Kaggle tiene varios datasets de letras + metadata (busca "song lyrics dataset",
  "Spotify million song dataset with lyrics", "Genius lyrics"). Descárgalo una vez y trabaja local.
- Ventaja: no dependes de ninguna API que te puedan matar, y tu proyecto es reproducible
  (un reclutador puede clonarlo y correrlo).

**Enriquecimiento opcional (APIs que sí funcionan y son gratis):**
- **Last.fm API** → tags/géneros y datos de artistas.
- **MusicBrainz** → metadata abierta.
- **Genius API** → letras frescas si quieres ampliar el catálogo.

**Mínimo viable de datos:** ~2.000–10.000 canciones con `title`, `artist`, `lyrics`.
Con eso ya recomiendas bien. No necesitas millones.

---

## 🗺️ Plan de construcción (por fases)

### Fase 0 — Setup (un rato)
- [ ] Crear repo + entorno virtual (`venv` o `conda`)
- [ ] `pip install` del stack
- [ ] Descargar dataset de letras y explorarlo en un notebook (tamaño, idiomas, nulos)

### Fase 1 — MVP en un fin de semana (esto ya se muestra)
- [ ] Limpiar dataset (quitar duplicados, letras vacías)
- [ ] Generar embeddings de cada canción (letra + `artist`/`title`)
- [ ] Construir índice FAISS y guardarlo en disco
- [ ] Función `buscar(query, k)` → top-k canciones por similitud semántica
- [ ] Streamlit mínimo: caja de texto → resultados
- ✅ **Hito:** ya recomienda por significado, aunque todavía sin explicaciones del LLM.
  Esto ya es mostrable a un profe.

### Fase 2 — La capa GenAI (lo que lo hace "inteligente")
- [ ] Conectar el LLM (empieza con el free tier)
- [ ] Prompt: recibe query + candidatas → devuelve las mejores **con explicación** de por qué encajan
- [ ] Manejar el caso "no hay buen match" con elegancia
- ✅ **Hito:** recomendaciones explicadas en lenguaje natural.

### Fase 3 — Pulir y desplegar
- [ ] Mejorar la UI (mostrar artista, un fragmento, tags)
- [ ] Desplegar en Hugging Face Spaces
- [ ] Escribir el README vendedor (con GIF/demo del sistema funcionando)
- ✅ **Hito:** link público que puedes pegar en LinkedIn y mandar a cualquiera.

### Stretch (cuando quieras lucirte)
- [ ] Filtros: década, idioma, "solo artistas europeos"
- [ ] Multilingüe: recomendar entre canciones en ES/EN/FR y responder en el idioma del usuario
- [ ] Explicar la recomendación citando versos concretos de la letra
- [ ] Pequeño feedback loop ("me gustó / no" para reordenar)

---

## ⚙️ Setup rápido (esqueleto)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pandas sentence-transformers faiss-cpu streamlit
# + el SDK del LLM que elijas (p.ej. mistralai / groq / openai)
```

Estructura sugerida del repo:

```
resonar/
├── data/                 # dataset de letras (no lo subas si es pesado; pon el link en el README)
├── build_index.py        # genera embeddings + índice FAISS (se corre una vez)
├── recommender.py        # buscar() + capa del LLM
├── app.py                # Streamlit
├── requirements.txt
└── README.md
```

---

## 📝 Bitácora de decisiones (para el README y para acordarte del "por qué")

- **Recomendación por letras, no por audio features** → más original y esquiva la deprecación de Spotify.
- **RAG en vez de fine-tuning** → más barato, más rápido de mostrar, y es justo el patrón que
  las empresas están contratando ahora.
- **Embeddings locales** → costo cero en la parte pesada; el LLM solo entra al final.

---

## ✅ Lo único para HOY

Antes de programar nada: **conseguir el dataset de letras y abrirlo en un notebook** para ver
qué tienes (cuántas canciones, qué idiomas, qué columnas). Todo lo demás se construye encima de eso.
