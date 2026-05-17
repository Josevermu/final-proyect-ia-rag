import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

from rag_engine import (
    cargar_documentos,
    crear_chunks,
    crear_vector_db,
    cargar_vector_db,
    buscar_con_puntaje,
    vector_db_existe,
    nombre_archivo,
    EMBEDDING_MODEL
)

# ==========================================
# CONFIG
# ==========================================

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
modelo = genai.GenerativeModel("gemini-2.5-flash")

UMBRAL_DEFAULT = 0.55

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Asistente Reglamento Académico",
    page_icon="📚",
    layout="wide"
)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:
    st.title("📚 Asistente RAG")
    st.caption("Konrad Lorenz — Acuerdo No. 01 de 2025")
    st.markdown("---")

    st.markdown("#### 🧠 Componentes del sistema")
    st.markdown(f"**Embeddings:** `{EMBEDDING_MODEL}`")
    st.markdown("**Dimensiones:** `384`")
    st.markdown("**Vector Store:** `ChromaDB (local)`")
    st.markdown("**LLM:** `gemini-2.5-flash`")

    st.markdown("---")

    st.markdown("#### ⚙️ Parámetros de recuperación")
    umbral = st.slider(
        "Umbral de similitud coseno",
        min_value=0.0,
        max_value=1.0,
        value=UMBRAL_DEFAULT,
        step=0.05,
        help=(
            "Si ningún chunk supera este umbral de similitud, "
            "el sistema responde que no encontró la información. "
            "Valor recomendado: 0.50 – 0.65"
        )
    )
    k_chunks = st.number_input(
        "Chunks a recuperar (k)",
        min_value=1, max_value=8, value=4, step=1
    )

    st.markdown("---")

    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.historial = []
        st.rerun()

    st.markdown("---")

    if st.button("🔄 Reprocesar documentos", use_container_width=True):
        with st.spinner("Procesando PDFs..."):
            docs = cargar_documentos()
            chunks = crear_chunks(docs)
            crear_vector_db(chunks)
            st.session_state.db_lista = True
        st.success(f"✅ {len(chunks)} chunks indexados.")

# ==========================================
# SESSION STATE
# ==========================================

if "historial" not in st.session_state:
    st.session_state.historial = []

if "db_lista" not in st.session_state:
    st.session_state.db_lista = vector_db_existe()

# ==========================================
# HEADER
# ==========================================

st.title("📚 Asistente del Reglamento Académico")
st.markdown(
    "Consulta el **Acuerdo No. 01 de 2025** — "
    "Reglamento Académico Institucional de la Konrad Lorenz. "
    "Las respuestas se generan exclusivamente desde el documento oficial."
)

if st.session_state.db_lista:
    st.success("✅ Base vectorial cargada y lista.")
else:
    st.warning(
        "⚠️ Base vectorial no encontrada. "
        "Haz clic en **Reprocesar documentos** en el panel lateral."
    )
    st.stop()

st.markdown("---")

# ==========================================
# MOSTRAR HISTORIAL
# ==========================================

for i, mensaje in enumerate(st.session_state.historial):
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["contenido"])

    if mensaje["rol"] == "assistant" and mensaje.get("fuentes"):
        with st.expander(f"📄 Fuentes consultadas ({len(mensaje['fuentes'])} fragmentos)"):
            for j, f in enumerate(mensaje["fuentes"]):
                col_txt, col_score = st.columns([4, 1])
                with col_txt:
                    pagina = f.get("pagina", "N/A")
                    archivo = nombre_archivo(f.get("archivo", "N/A"))
                    st.markdown(f"**Fragmento {j+1}** — Pág. `{pagina}` | Archivo: `{archivo}`")
                    texto = f["texto"]
                    st.caption(texto[:300] + "…" if len(texto) > 300 else texto)
                with col_score:
                    sim = f["similitud"]
                    icono = "🟢" if sim >= 0.70 else "🟡" if sim >= 0.55 else "🔴"
                    st.metric("Similitud", f"{sim:.1%}")
                    st.markdown(f"<center>{icono}</center>", unsafe_allow_html=True)
                st.divider()

# ==========================================
# INPUT Y PIPELINE RAG
# ==========================================

pregunta = st.chat_input("Escribe tu pregunta sobre el reglamento académico…")

if pregunta:

    # — Mostrar pregunta del usuario —
    with st.chat_message("user"):
        st.markdown(pregunta)
    st.session_state.historial.append({
        "rol": "user",
        "contenido": pregunta,
        "fuentes": []
    })

    # — Pipeline RAG —
    with st.chat_message("assistant"):
        with st.spinner("Buscando en el reglamento…"):

            db = cargar_vector_db()
            resultados = buscar_con_puntaje(db, pregunta, k=int(k_chunks))
            validos = [r for r in resultados if r["similitud"] >= umbral]

            # — Sin resultados suficientemente similares —
            if not validos:
                respuesta_texto = (
                    "❌ **No encuentro esa información en el reglamento académico.**\n\n"
                    "La consulta no coincidió con ningún fragmento relevante del "
                    "Acuerdo No. 01 de 2025. Intenta reformular la pregunta o "
                    "consulta directamente el documento oficial.\n\n"
                    f"_(Mejor similitud encontrada: "
                    f"{resultados[0]['similitud']:.1%} — umbral mínimo: {umbral:.0%})_"
                )
                st.markdown(respuesta_texto)
                fuentes_info = []

            # — Con resultados válidos: construir prompt aumentado —
            else:
                contexto = "\n\n---\n\n".join(
                    [r["doc"].page_content for r in validos]
                )

                prompt_aumentado = f"""
<ROL>
Eres un asistente experto en el Reglamento Académico Institucional de la
Konrad Lorenz Fundación Universitaria (Acuerdo No. 01 de 2025).
</ROL>

<OBJETIVO>
Responder preguntas de estudiantes y docentes usando EXCLUSIVAMENTE
el contexto proporcionado más abajo.
</OBJETIVO>

<REGLAS_ESTRICTAS>
1. ÚNICAMENTE usa información del bloque <CONTEXTO>. No uses conocimiento externo.
2. Si la respuesta no está claramente en el contexto, responde exactamente:
   "No encuentro esa información en el reglamento."
3. Cuando el contexto mencione artículos o numerales, cítalos en tu respuesta.
4. Responde en español claro, formal y académico.
5. Nunca inventes artículos ni informacion que no esté en el contexto.
6. Si la información es parcial, indícalo de forma explícita.
</REGLAS_ESTRICTAS>

<CONTEXTO>
{contexto}
</CONTEXTO>

<PREGUNTA>
{pregunta}
</PREGUNTA>

<FORMATO_DE_RESPUESTA>
### Respuesta

[Respuesta aquí, citando artículos o numerales si aparecen en el contexto]

### Fragmentos del reglamento utilizados
- [Resumen de una línea por cada fragmento que efectivamente usaste]
</FORMATO_DE_RESPUESTA>
"""
                respuesta = modelo.generate_content(prompt_aumentado)
                respuesta_texto = respuesta.text
                st.markdown(respuesta_texto)

                fuentes_info = []
                for r in validos:
                    fuentes_info.append({
                        "pagina": r["doc"].metadata.get("page", "N/A"),
                        "archivo": r["doc"].metadata.get(
                            "fuente",
                            r["doc"].metadata.get("source", "N/A")
                        ),
                        "texto": r["doc"].page_content,
                        "similitud": r["similitud"]
                    })

                with st.expander(f"📄 Fuentes consultadas ({len(fuentes_info)} fragmentos)"):
                    for j, f in enumerate(fuentes_info):
                        col_txt, col_score = st.columns([4, 1])
                        with col_txt:
                            archivo = nombre_archivo(f.get("archivo", "N/A"))
                            st.markdown(
                                f"**Fragmento {j+1}** — "
                                f"Pág. `{f.get('pagina', 'N/A')}` | "
                                f"Archivo: `{archivo}`"
                            )
                            texto = f["texto"]
                            st.caption(texto[:300] + "…" if len(texto) > 300 else texto)
                        with col_score:
                            sim = f["similitud"]
                            icono = "🟢" if sim >= 0.70 else "🟡" if sim >= 0.55 else "🔴"
                            st.metric("Similitud", f"{sim:.1%}")
                            st.markdown(f"<center>{icono}</center>", unsafe_allow_html=True)
                        st.divider()

    st.session_state.historial.append({
        "rol": "assistant",
        "contenido": respuesta_texto,
        "fuentes": fuentes_info
    })
