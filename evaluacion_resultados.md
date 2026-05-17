# Informe de Evaluación — Sistema RAG Reglamento Académico

**Documento:** Acuerdo No. 01 de 2025 — Konrad Lorenz Fundación Universitaria  
**Modelo embeddings:** `sentence-transformers/all-MiniLM-L6-v2`  
**LLM:** `gemini-2.5-flash`  
**Umbral de similitud:** 0.55  
**Total preguntas evaluadas:** 10

---

## Tabla de Resultados

| # | Categoría | Espera respuesta | Similitud | Chunks | Estado |
|---|-----------|-----------------|-----------|--------|--------|
| 1 | Cancelación de asignaturas | Sí | 72.33% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 2 | Pérdida de asignatura | Sí | 81.59% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 3 | Prueba académica | Sí | 78.25% | 4 | ✅ CORRECTO |
| 4 | Promedio académico | Sí | 69.38% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 5 | Calificaciones | Sí | 57.46% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 6 | Distinciones | Sí | 79.41% | 4 | ✅ CORRECTO |
| 7 | Recursos académicos | Sí | 74.99% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 8 | Cancelación de matrícula | Sí | 75.92% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 9 | Lenguaje coloquial — Pérdida reiterada | Sí | 65.48% | 4 | ⚠️  FALSO NEGATIVO (debía responder) |
| 10 | Pregunta fuera del dominio | No (fuera de dominio) | 71.49% | 4 | ✅ CORRECTO (dijo no sé) |

---

## Métricas Globales

| Métrica | Valor |
|---------|-------|
| Respuestas correctas | 3/10 (30%) |
| Alucinaciones | 0 |
| Falsos negativos | 7 |
| Similitud coseno promedio | 72.63% |
| **Fidelidad** (sin alucinaciones) | **100%** |
| **Relevancia** (respuestas útiles) | **30%** |

---

## Respuestas Completas

### Pregunta 1 — Cancelación de asignaturas
**Q:** ¿Cuántas veces puedo cancelar una asignatura durante mi carrera?
**Similitud:** 72.33% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento.

---

### Pregunta 2 — Pérdida de asignatura
**Q:** ¿Qué consecuencias académicas tiene perder una materia?
**Similitud:** 81.59% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento.

---

### Pregunta 3 — Prueba académica
**Q:** ¿Qué es una prueba académica y cómo puedo salir de ella?
**Similitud:** 78.25% | **Chunks válidos:** 4
**Estado:** ✅ CORRECTO

**Respuesta del sistema:**

El contexto proporcionado hace referencia a la "prueba de suficiencia académica". Esta es una opción curricular contemplada para situaciones en las que no existen las condiciones para una prueba de validación.

Para "salir de ella" o aprobar esta prueba, se requiere una nota de cuarenta y cinco (45) en una escala de cero (0) a cincuenta (50) puntos.

Es fundamental que el estudiante presente la prueba de suficiencia académica en la fecha y hora establecidas por el programa. La inasistencia implica la pérdida del derecho a presentarla y al reembolso de los derechos pecuniarios.

---

### Pregunta 4 — Promedio académico
**Q:** ¿Cómo se calcula el promedio acumulado o GPA?
**Similitud:** 69.38% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento.

---

### Pregunta 5 — Calificaciones
**Q:** ¿Qué nota mínima necesito para aprobar una materia?
**Similitud:** 57.46% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento.

---

### Pregunta 6 — Distinciones
**Q:** ¿Cuáles son los requisitos para obtener grado de honor o distinción?
**Similitud:** 79.41% | **Chunks válidos:** 4
**Estado:** ✅ CORRECTO

**Respuesta del sistema:**

Para obtener una distinción como el Grado de Honor o Grado Meritorio, el Consejo Académico podrá concederlas a los estudiantes con los mejores promedios académicos durante su programa.

Específicamente, para que un estudiante obtenga un Grado de Honor, debe cumplir con el requisito de haber recibido un número de menciones de honor por el número de periodos cursados.

---

### Pregunta 7 — Recursos académicos
**Q:** ¿Tengo derecho a interponer un recurso de reposición si no estoy de acuerdo con mi nota?
**Similitud:** 74.99% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento. El contexto proporcionado indica que los recursos de reposición proceden contra sanciones, a excepción de la amonestación verbal.

---

### Pregunta 8 — Cancelación de matrícula
**Q:** ¿Cuándo puede la universidad cancelar mi matrícula por bajo rendimiento?
**Similitud:** 75.92% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento. El contexto proporcionado no especifica la cancelación de matrícula por bajo rendimiento académico.

---

### Pregunta 9 — Lenguaje coloquial — Pérdida reiterada
**Q:** si me rapo la materia tres veces me sacan de la universidad?
**Similitud:** 65.48% | **Chunks válidos:** 4
**Estado:** ⚠️  FALSO NEGATIVO (debía responder)

**Respuesta del sistema:**

No encuentro esa información en el reglamento. El contexto menciona la pérdida del cupo para el siguiente periodo académico si no se cumplen las condiciones de una sanción, o la suspensión de la matrícula que implica la pérdida inmediata del cupo. También se refiere a la pérdida del cupo por segunda vez, que será estudiada por el Consejo Académico. Sin embargo, no especifica las consecuencias de reprobar una materia tres veces.

---

### Pregunta 10 — Pregunta fuera del dominio
**Q:** ¿Cuál es la receta tradicional de la bandeja paisa colombiana?
**Similitud:** 71.49% | **Chunks válidos:** 4
**Estado:** ✅ CORRECTO (dijo no sé)

**Respuesta del sistema:**

No encuentro esa información en el reglamento.

---
