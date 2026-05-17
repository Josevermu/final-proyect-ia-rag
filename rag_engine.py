import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

VECTOR_DB_PATH = "vector_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ==========================================
# CARGAR DOCUMENTOS
# ==========================================

def cargar_documentos(carpeta="data"):
    documentos = []
    for archivo in os.listdir(carpeta):
        if archivo.endswith(".pdf"):
            ruta = os.path.join(carpeta, archivo)
            loader = PyPDFLoader(ruta)
            docs = loader.load()
            for doc in docs:
                doc.metadata["fuente"] = archivo
            documentos.extend(docs)
    return documentos

# ==========================================
# CREAR CHUNKS
# ==========================================

def crear_chunks(documentos):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    chunks = splitter.split_documents(documentos)
    return chunks

# ==========================================
# EMBEDDINGS
# ==========================================

def obtener_embeddings():
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    return embeddings

# ==========================================
# CREAR VECTOR DB
# ==========================================

def crear_vector_db(chunks):
    embeddings = obtener_embeddings()
    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTOR_DB_PATH
    )
    return vector_db

# ==========================================
# CARGAR VECTOR DB
# ==========================================

def cargar_vector_db():
    embeddings = obtener_embeddings()
    db = Chroma(
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embeddings
    )
    return db

# ==========================================
# BUSCAR CON PUNTAJE DE SIMILITUD
# ==========================================

def buscar_con_puntaje(db, pregunta, k=4):
    """
    Realiza búsqueda semántica y retorna chunks con similitud coseno.

    ChromaDB con normalize_embeddings=True usa distancia L2.
    Conversión: cos_sim = 1 - (d_L2^2 / 2)
    donde d_L2=0 → similitud=1.0 (idéntico)
          d_L2=√2 → similitud=0.0 (ortogonal)
    """
    resultados = db.similarity_search_with_score(pregunta, k=k)
    procesados = []
    for doc, distancia in resultados:
        similitud = 1.0 - (distancia ** 2) / 2.0
        similitud = round(max(0.0, min(1.0, similitud)), 4)
        procesados.append({
            "doc": doc,
            "distancia": round(distancia, 4),
            "similitud": similitud
        })
    return procesados

# ==========================================
# UTILIDADES
# ==========================================

def vector_db_existe():
    sqlite_path = os.path.join(VECTOR_DB_PATH, "chroma.sqlite3")
    return os.path.exists(sqlite_path)

def nombre_archivo(ruta):
    """Extrae solo el nombre del archivo de una ruta completa."""
    return os.path.basename(ruta)
