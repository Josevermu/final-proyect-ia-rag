"""
Evaluación del sistema RAG — 10 preguntas de prueba
Ejecutar con: python evaluacion.py

Genera un reporte en consola y guarda los resultados en evaluacion_resultados.md
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai
from rag_engine import cargar_vector_db, buscar_con_puntaje

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
modelo_llm = genai.GenerativeModel("gemini-2.5-flash")

UMBRAL = 0.55
K = 4

# ==========================================
# BANCO DE PREGUNTAS DE PRUEBA
# ==========================================

PREGUNTAS = [
    {
        "id": 1,
        "pregunta": "¿Cuántas veces puedo cancelar una asignatura durante mi carrera?",
        "categoria": "Cancelación de asignaturas",
        "espera_respuesta": True
    },
    {
        "id": 2,
        "pregunta": "¿Qué consecuencias académicas tiene perder una materia?",
        "categoria": "Pérdida de asignatura",
        "espera_respuesta": True
    },
    {
        "id": 3,
        "pregunta": "¿Qué es una prueba académica y cómo puedo salir de ella?",
        "categoria": "Prueba académica",
        "espera_respuesta": True
    },
    {
        "id": 4,
        "pregunta": "¿Cómo se calcula el promedio acumulado o GPA?",
        "categoria": "Promedio académico",
        "espera_respuesta": True
    },
    {
        "id": 5,
        "pregunta": "¿Qué nota mínima necesito para aprobar una materia?",
        "categoria": "Calificaciones",
        "espera_respuesta": True
    },
    {
        "id": 6,
        "pregunta": "¿Cuáles son los requisitos para obtener grado de honor o distinción?",
        "categoria": "Distinciones",
        "espera_respuesta": True
    },
    {
        "id": 7,
        "pregunta": "¿Tengo derecho a interponer un recurso de reposición si no estoy de acuerdo con mi nota?",
        "categoria": "Recursos académicos",
        "espera_respuesta": True
    },
    {
        "id": 8,
        "pregunta": "¿Cuándo puede la universidad cancelar mi matrícula por bajo rendimiento?",
        "categoria": "Cancelación de matrícula",
        "espera_respuesta": True
    },
    {
        "id": 9,
        "pregunta": "si me rapo la materia tres veces me sacan de la universidad?",
        "categoria": "Lenguaje coloquial — Pérdida reiterada",
        "espera_respuesta": True
    },
    {
        "id": 10,
        "pregunta": "¿Cuál es la receta tradicional de la bandeja paisa colombiana?",
        "categoria": "Pregunta fuera del dominio",
        "espera_respuesta": False
    },
]


# ==========================================
# FUNCIÓN DE CONSULTA RAG
# ==========================================

def consultar_rag(pregunta, umbral=UMBRAL, k=K):
    db = cargar_vector_db()
    resultados = buscar_con_puntaje(db, pregunta, k=k)
    validos = [r for r in resultados if r["similitud"] >= umbral]

    if not validos:
        return {
            "respuesta": "No encuentro esa información en el reglamento.",
            "fuentes": [],
            "mejor_similitud": resultados[0]["similitud"] if resultados else 0.0,
            "chunks_validos": 0,
            "respondio_no_se": True
        }

    contexto = "\n\n---\n\n".join([r["doc"].page_content for r in validos])

    prompt = f"""
<ROL>Eres un asistente experto en el Reglamento Académico Institucional de la Konrad Lorenz.</ROL>

<REGLAS>
- Usa ÚNICAMENTE el contexto proporcionado.
- Si no está en el contexto, responde: "No encuentro esa información en el reglamento."
- Sé conciso. Máximo 3 párrafos.
</REGLAS>

<CONTEXTO>
{contexto}
</CONTEXTO>

<PREGUNTA>
{pregunta}
</PREGUNTA>
"""
    respuesta = modelo_llm.generate_content(prompt)
    texto = respuesta.text

    respondio_no_se = (
        "no encuentro" in texto.lower()
        or "no está en" in texto.lower()
        or "no se encuentra" in texto.lower()
    )

    return {
        "respuesta": texto,
        "fuentes": validos,
        "mejor_similitud": validos[0]["similitud"],
        "chunks_validos": len(validos),
        "respondio_no_se": respondio_no_se
    }


# ==========================================
# EVALUACIÓN
# ==========================================

def evaluar():
    print("\n" + "=" * 70)
    print("  EVALUACIÓN DEL SISTEMA RAG — REGLAMENTO KONRAD LORENZ")
    print("=" * 70)

    resultados_eval = []

    for item in PREGUNTAS:
        print(f"\n[{item['id']}/10] {item['categoria']}")
        print(f"  P: {item['pregunta']}")

        resultado = consultar_rag(item["pregunta"])

        espera_respuesta = item["espera_respuesta"]
        respondio_no_se = resultado["respondio_no_se"]

        # Determinar resultado
        if espera_respuesta and not respondio_no_se:
            estado = "✅ CORRECTO"
            alucinacion = False
        elif not espera_respuesta and respondio_no_se:
            estado = "✅ CORRECTO (dijo no sé)"
            alucinacion = False
        elif espera_respuesta and respondio_no_se:
            estado = "⚠️  FALSO NEGATIVO (debía responder)"
            alucinacion = False
        else:
            estado = "❌ ALUCINACIÓN (respondió fuera de dominio)"
            alucinacion = True

        print(f"  Similitud máxima: {resultado['mejor_similitud']:.2%}")
        print(f"  Chunks válidos:   {resultado['chunks_validos']}")
        print(f"  Estado:           {estado}")
        print(f"  R (extracto):     {resultado['respuesta'][:150]}…")

        resultados_eval.append({
            "id": item["id"],
            "pregunta": item["pregunta"],
            "categoria": item["categoria"],
            "espera_respuesta": espera_respuesta,
            "respondio_no_se": respondio_no_se,
            "mejor_similitud": resultado["mejor_similitud"],
            "chunks_validos": resultado["chunks_validos"],
            "estado": estado,
            "alucinacion": alucinacion,
            "respuesta_completa": resultado["respuesta"]
        })

    # ==========================================
    # RESUMEN
    # ==========================================

    correctos = sum(1 for r in resultados_eval if "CORRECTO" in r["estado"])
    alucinaciones = sum(1 for r in resultados_eval if r["alucinacion"])
    falsos_negativos = sum(1 for r in resultados_eval if "FALSO NEGATIVO" in r["estado"])
    similitud_promedio = sum(r["mejor_similitud"] for r in resultados_eval) / len(resultados_eval)

    print("\n" + "=" * 70)
    print("  RESUMEN DE EVALUACIÓN")
    print("=" * 70)
    print(f"  Total preguntas:        {len(PREGUNTAS)}")
    print(f"  Respuestas correctas:   {correctos}/{len(PREGUNTAS)} ({correctos/len(PREGUNTAS):.0%})")
    print(f"  Alucinaciones:          {alucinaciones}")
    print(f"  Falsos negativos:       {falsos_negativos}")
    print(f"  Similitud promedio:     {similitud_promedio:.2%}")
    print(f"  Fidelidad estimada:     {(len(PREGUNTAS)-alucinaciones)/len(PREGUNTAS):.0%}")
    print(f"  Relevancia estimada:    {correctos/len(PREGUNTAS):.0%}")

    # ==========================================
    # GUARDAR REPORTE MARKDOWN
    # ==========================================

    guardar_reporte(resultados_eval, correctos, alucinaciones, falsos_negativos, similitud_promedio)
    print("\n  📄 Reporte guardado en: evaluacion_resultados.md")
    print("=" * 70 + "\n")


def guardar_reporte(resultados, correctos, alucinaciones, falsos_negativos, similitud_prom):
    lineas = [
        "# Informe de Evaluación — Sistema RAG Reglamento Académico",
        "",
        "**Documento:** Acuerdo No. 01 de 2025 — Konrad Lorenz Fundación Universitaria  ",
        "**Modelo embeddings:** `sentence-transformers/all-MiniLM-L6-v2`  ",
        "**LLM:** `gemini-2.5-flash`  ",
        "**Umbral de similitud:** 0.55  ",
        f"**Total preguntas evaluadas:** {len(resultados)}",
        "",
        "---",
        "",
        "## Tabla de Resultados",
        "",
        "| # | Categoría | Espera respuesta | Similitud | Chunks | Estado |",
        "|---|-----------|-----------------|-----------|--------|--------|",
    ]

    for r in resultados:
        espera = "Sí" if r["espera_respuesta"] else "No (fuera de dominio)"
        lineas.append(
            f"| {r['id']} | {r['categoria']} | {espera} "
            f"| {r['mejor_similitud']:.2%} "
            f"| {r['chunks_validos']} "
            f"| {r['estado']} |"
        )

    total = len(resultados)
    lineas += [
        "",
        "---",
        "",
        "## Métricas Globales",
        "",
        f"| Métrica | Valor |",
        f"|---------|-------|",
        f"| Respuestas correctas | {correctos}/{total} ({correctos/total:.0%}) |",
        f"| Alucinaciones | {alucinaciones} |",
        f"| Falsos negativos | {falsos_negativos} |",
        f"| Similitud coseno promedio | {similitud_prom:.2%} |",
        f"| **Fidelidad** (sin alucinaciones) | **{(total-alucinaciones)/total:.0%}** |",
        f"| **Relevancia** (respuestas útiles) | **{correctos/total:.0%}** |",
        "",
        "---",
        "",
        "## Respuestas Completas",
        "",
    ]

    for r in resultados:
        lineas += [
            f"### Pregunta {r['id']} — {r['categoria']}",
            f"**Q:** {r['pregunta']}",
            f"**Similitud:** {r['mejor_similitud']:.2%} | **Chunks válidos:** {r['chunks_validos']}",
            f"**Estado:** {r['estado']}",
            "",
            "**Respuesta del sistema:**",
            "",
            r["respuesta_completa"],
            "",
            "---",
            "",
        ]

    with open("evaluacion_resultados.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))


if __name__ == "__main__":
    evaluar()
