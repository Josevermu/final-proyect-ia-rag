# Asistente RAG — Reglamento Académico Konrad Lorenz

Asistente inteligente basado en **Retrieval-Augmented Generation (RAG)** para
consultar el Acuerdo No. 01 de 2025 — Reglamento Académico Institucional de la
Konrad Lorenz Fundación Universitaria. El sistema responde preguntas usando
exclusivamente el contenido del documento oficial, evitando alucinaciones.

---

## Arquitectura del sistema

PDF Oficial (Acuerdo 01/2025)
│
▼
┌─────────────────┐
│  PyPDFLoader    │  ← Extrae texto página por página con metadata
└────────┬────────┘
│
▼
┌─────────────────────────────┐
│ RecursiveCharacterTextSplitter│  ← chunk_size=800, overlap=100
└────────────┬────────────────┘
│
▼
┌──────────────────────────────────────┐
│ HuggingFaceEmbeddings                │
│ (all-MiniLM-L6-v2 — 384 dims)       │  ← Vectorización local
└──────────────────┬───────────────────┘
│
▼
┌──────────────────────────────┐
│       ChromaDB (local)       │  ← Persistencia en disco (vector_db/)
└──────────────┬───────────────┘
│  similarity_search_with_score (similitud coseno)
▼
┌──────────────────────────────┐
│    Prompt Aumentado (RAG)    │  ← Contexto + pregunta + reglas estrictas
└──────────────┬───────────────┘
│
▼
┌──────────────────────────────┐
│     Gemini 2.5 Flash (LLM)  │  ← Genera respuesta basada solo en contexto
└──────────────┬───────────────┘
│
▼
Respuesta al usuario
(con fuentes y similitud)

---

## Tecnologías utilizadas

| Componente        | Tecnología                                  |
|-------------------|---------------------------------------------|
| Interfaz gráfica  | Streamlit                                   |
| Carga de PDFs     | LangChain + PyPDFLoader                     |
| Chunking          | RecursiveCharacterTextSplitter (LangChain)  |
| Embeddings        | `sentence-transformers/all-MiniLM-L6-v2`    |
| Vector Store      | ChromaDB (persistencia local)               |
| LLM               | Google Gemini 2.5 Flash (vía API)           |
| Variables de entorno | python-dotenv                            |

---

## Justificación del modelo de embeddings

Se eligió `sentence-transformers/all-MiniLM-L6-v2` por las siguientes razones:

- **Ejecución local:** No requiere API externa para la vectorización.
- **Eficiencia:** 384 dimensiones, rápido en CPU, bajo consumo de memoria.
- **Soporte para español:** Entrenado en datos multilingües con buen desempeño en textos legales/académicos en español.
- **Similitud semántica:** Captura correctamente sinónimos y lenguaje coloquial
  (ej. *"perder la materia"* → recupera chunks sobre *"cancelación por bajo rendimiento"*).

---

## Proceso de ingesta y vectorización

### 1. Carga de documentos
`PyPDFLoader` extrae el texto del PDF página por página, preservando metadata
de número de página y nombre de archivo para referencia en las fuentes.

### 2. Chunking
`RecursiveCharacterTextSplitter` divide el texto con los siguientes parámetros:

```python
chunk_size    = 800   # caracteres por fragmento
chunk_overlap = 100   # caracteres de solapamiento entre fragmentos
separators    = ["\n\n", "\n", ".", " ", ""]
```

El solapamiento de 100 caracteres garantiza que ideas que cruzan el límite
de un chunk no se pierdan en la recuperación.

### 3. Vectorización
Cada chunk se convierte en un vector de 384 dimensiones usando el modelo de
embeddings. Los vectores se normalizan 

### 4. Almacenamiento
Los vectores se persisten en `vector_db/` usando ChromaDB con índice HNSW,
lo que permite búsquedas eficientes por similitud semántica sin necesidad
de servidor externo.

---

## Construcción del Prompt Aumentado

El prompt sigue una estructura estricta para prevenir alucinaciones:

<ROL>        → Define el asistente como experto en el reglamento

<OBJETIVO>   → Responder usando exclusivamente el contexto

<REGLAS>     → 6 reglas estrictas anti-alucinación

<CONTEXTO>   → Chunks recuperados por similitud semántica (k=4)

<PREGUNTA>   → Consulta del usuario

<FORMATO>    → Estructura de respuesta con citas de artículos

La regla clave: si la respuesta no aparece en `<CONTEXTO>`, el modelo debe
responder exactamente *"No encuentro esa información en el reglamento."*

Adicionalmente, si ningún chunk supera el umbral de similitud configurado
(default: 0.55), el sistema rechaza la consulta antes de llamar al LLM,
garantizando una segunda capa de protección contra alucinaciones.

---

## Informe de resultados (Evaluación)

Se evaluaron 10 preguntas de prueba cubriendo distintos escenarios:

| #  | Categoría                          | Tipo                  |
|----|------------------------------------|-----------------------|
| 1  | Cancelación de asignaturas         | Pregunta directa      |
| 2  | Pérdida de asignatura              | Pregunta directa      |
| 3  | Prueba académica                   | Pregunta conceptual   |
| 4  | Cálculo del promedio acumulado     | Pregunta técnica      |
| 5  | Nota mínima para aprobar           | Pregunta directa      |
| 6  | Requisitos para distinción de honor| Pregunta directa      |
| 7  | Recursos de reposición             | Pregunta de derechos  |
| 8  | Cancelación de matrícula           | Pregunta de política  |
| 9  | "si me rapo la materia tres veces" | Lenguaje coloquial    |
| 10 | Receta de bandeja paisa            | Fuera del dominio     |

### Métricas

| Métrica              | Descripción                                              |
|----------------------|----------------------------------------------------------|
| **Fidelidad**        | % de respuestas que no inventaron información externa    |
| **Relevancia**       | % de respuestas donde el chunk recuperado fue útil       |
| **Anti-alucinación** | Capacidad de responder "no sé" cuando corresponde        |

> Los resultados completos se generan ejecutando `python evaluacion.py`
> y quedan guardados en `evaluacion_resultados.md`.

---

## Instalación y ejecución

### Requisitos previos
- Python 3.10 o superior
- Cuenta de Google AI Studio para obtener la API key de Gemini

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo

# 2. Crear y activar entorno virtual
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
# Crear archivo .env en la raíz con:
# GEMINI_API_KEY=tu_api_key_aqui

# 5. Ejecutar la aplicación
streamlit run app.py

# 6. (Opcional) Ejecutar evaluación
python evaluacion.py
```

### Estructura del proyecto

├── app.py                          # Interfaz Streamlit (GUI principal)

├── rag_engine.py                   # Núcleo RAG: carga, chunks, embeddings, búsqueda

├── evaluacion.py                   # Script de evaluación con 10 preguntas

├── requirements.txt                # Dependencias del proyecto

├── .env                            # API keys (no subir a git)

├── .gitignore

├── data/
│   └── Acuerdo-No.-01-de-2025-... # Documento fuente del reglamento

├── vector_db/                      # Base vectorial ChromaDB (persistida)

└── evaluacion_resultados.md        # Reporte generado por evaluacion.py

---

## 🔒 Seguridad y privacidad

- Los embeddings se generan **100% localmente** con `sentence-transformers`.
- El documento del reglamento **nunca se envía** a servicios externos.
- Solo el **contexto relevante** (chunks recuperados) y la pregunta del usuario
  se envían a la API de Gemini para generar la respuesta final.
- La API key se gestiona mediante variables de entorno (`.env`) y está
  excluida del repositorio vía `.gitignore`.

---

## 👥 Equipo

Proyecto desarrollado para la materia **Desarrollo de Aplicaciones con IA** —
Konrad Lorenz Fundación Universitaria.

## Evidencias

![alt text](evidencias/image.png)
![alt text](evidencias/image-1.png)
![alt text](evidencias/image-3.png)
![alt text](evidencias/image-2.png)
![alt text](evidencias/image-4.png)
