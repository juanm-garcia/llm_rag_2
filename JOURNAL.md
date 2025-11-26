# Journal - Trabajo Práctico Final: Sistema RAG con Greenpeace Research

**Alumno:** Juan
**Materia:** LLM y RAG
**Fecha inicio:** 24 de Noviembre, 2025

---

## Objetivo del Proyecto

Desarrollar y evaluar un sistema RAG sobre la base de conocimiento de Greenpeace Research, implementando al menos 5 nuevas funcionalidades y realizando 25 experimentos, evaluados con las métricas:
- Correctitud
- Relevancia  
- Fundamentación
- Relevancia de la Recuperación

**Requisitos mínimos:**
- ✅ Base de conocimiento: 300+ documentos (Greenpeace Research)
- 🔄 Conjunto de pruebas sintético: 75+ preguntas
- 🔄 Evaluación sistema RAG baseline
- 🔄 5+ funcionalidades nuevas
- 🔄 25+ experimentos

---

## Fase 1: Setup Inicial

### Paso 1.1: Configuración del entorno
- Configurar Gemini API como LLM principal (gratuito)
- Usar embeddings locales (HuggingFace) para minimizar costos
- Configurar ChromaDB para vector store

### Paso 1.2: Análisis de la base de conocimiento
- Explorar documentos de Greenpeace (296 PDFs + 37 MDs)
- Verificar greenpeace.csv para metadata

---

## Fase 2: Carga de Documentos y Sistema RAG Base

### Paso 2.1: Cargar documentos de Greenpeace
- Implementar carga de PDFs usando PyPDFLoader
- Implementar carga de archivos Markdown
- Aplicar fragmentación inicial (RecursiveCharacterTextSplitter)

### Paso 2.2: Crear sistema RAG baseline
- Implementar clase RAG base reutilizando código existente
- Configurar con Gemini como LLM
- Configurar embeddings locales
- Indexar documentos en ChromaDB

---

## Fase 3: Generación de Dataset Sintético

### Paso 3.1: Generar 75+ preguntas de prueba
- Usar generador de preguntas del archivo 03_rags_evaluación.py
- Generar preguntas sintéticas a partir de contextos de Greenpeace
- Generar respuestas ground truth
- Extraer fragmentos relevantes
- Evolucionar preguntas para variedad

### Paso 3.2: Filtrar y validar preguntas
- Verificar groundedness (score >= 4)
- Verificar relevancia (score >= 4)
- Asegurar 75+ preguntas válidas

---

## Fase 4: Evaluación Baseline

### Paso 4.1: Evaluar sistema RAG inicial
- Ejecutar las 75 preguntas en el sistema base
- Calcular métricas:
  - Correctitud (%)
  - Relevancia (%)
  - Fundamentación (%)
  - Relevancia de Recuperación (%)
- Registrar resultados como baseline

---

## Fase 5: Experimentos

### Funcionalidades a implementar (mínimo 5):

1. **Fragmentación avanzada**
   - Experimentos con diferentes chunk_size y chunk_overlap
   - Fragmentación semántica
   - Fragmentación por headers (Markdown)

2. **Transformaciones de consultas**
   - Multi-Query
   - RAG Fusion
   - Descomposición en sub-preguntas
   - Step-back prompting
   - HyDE (Hypothetical Document Embeddings)

3. **Recuperación avanzada**
   - Variación de k documentos recuperados
   - Re-ranking con scores
   - Filtrado por relevancia

4. **Ruteo de consultas**
   - Ruteo lógico por categorías
   - Ruteo semántico

5. **Optimizaciones adicionales**
   - Diferentes modelos de embeddings
   - Ajustes en prompts de generación
   - Combinación de técnicas

### Experimentos planeados (mínimo 25):

**Fragmentación (5 experimentos):**
1. chunk_size=500, overlap=50
2. chunk_size=1000, overlap=100
3. chunk_size=1500, overlap=150
4. Fragmentación semántica (percentile 95)
5. Fragmentación por headers Markdown

**Recuperación - variación k (3 experimentos):**
6. k=3
7. k=5
8. k=10

**Transformaciones de consultas (5 experimentos):**
9. Multi-Query (5 variaciones)
10. RAG Fusion
11. Descomposición individual
12. Descomposición recursiva
13. Step-back prompting

**HyDE (2 experimentos):**
14. HyDE básico
15. HyDE + Multi-Query

**Re-ranking y filtrado (3 experimentos):**
16. Re-ranking por scores
17. Filtrado por threshold de relevancia
18. RAG Fusion con re-ranking

**Combinaciones (7 experimentos):**
19. Semantic chunking + k=5
20. Semantic chunking + Multi-Query
21. chunk_size=1000 + RAG Fusion + k=5
22. Markdown headers + Step-back + k=10
23. chunk_size=500 + HyDE + k=3
24. Filtrado + Re-ranking + k=10
25. Best combination: mejores técnicas identificadas

---

## Fase 6: Análisis de Resultados

### Paso 6.1: Comparar métricas
- Crear tabla comparativa de todos los experimentos
- Identificar mejores configuraciones por métrica
- Analizar trade-offs

### Paso 6.2: Conclusiones
- Documentar aprendizajes
- Recomendar configuración óptima
- Identificar limitaciones y trabajo futuro

---

## Estado Actual: FASE 1 COMPLETADA - ESTRUCTURA DEL PROYECTO LISTA

**Última actualización:** 2025-11-24

---

## ✅ Progreso Completado

### Fase 1: Setup Inicial - COMPLETADO

**Archivos creados:**

1. **trabajo_final_rag.py** - Script principal con todas las clases base:
   - `RAGSystem`: Sistema RAG configurable con múltiples estrategias
   - `TestsetGenerator`: Generación de datasets sintéticos
   - `RAGEvaluator`: Evaluación con 4 métricas (Correctness, Relevance, Grounding, Retrieval Relevance)

2. **run_baseline.py** - Script para ejecutar baseline:
   - Carga documentos de Greenpeace (PDFs + Markdowns)
   - Genera dataset sintético de 75+ preguntas
   - Evalúa sistema RAG baseline
   - Guarda resultados en results/

3. **run_experiments.py** - Script para ejecutar los 25 experimentos:
   - 5 experimentos de fragmentación
   - 3 experimentos variando k
   - 2 experimentos con Multi-Query y RAG Fusion
   - 3 experimentos combinados
   - Genera tabla comparativa final

4. **run_pipeline.py** - Pipeline completo end-to-end:
   - Verificación de entorno
   - Ejecución automática de todas las fases
   - Checkpoints para continuar si se interrumpe
   - Resumen final con estadísticas

5. **Archivos de configuración:**
   - `requirements.txt`: Todas las dependencias del proyecto
   - `.gitignore`: Archivos a ignorar en git
   - `README.md`: Documentación completa del proyecto
   - `JOURNAL.md`: Este archivo de seguimiento

### Estructura del Proyecto

```
itba_llm_rag/
├── trabajo_final_rag.py          # ✅ Core del sistema
├── run_pipeline.py                # ✅ Pipeline completo
├── run_baseline.py                # ✅ Solo baseline
├── run_experiments.py             # ✅ Solo experimentos
├── requirements.txt               # ✅ Dependencias
├── JOURNAL.md                     # ✅ Este archivo
├── README.md                      # ✅ Documentación
├── .gitignore                     # ✅ Git config
│
├── greenpeace/                    # ✅ Base de conocimiento
│   ├── docs/                      # 296 PDFs + 37 MDs
│   └── greenpeace.csv
│
├── results/                       # 🔄 Se generará al ejecutar
│   ├── testset.json
│   ├── baseline_results.json
│   ├── experiment_*.json
│   └── comparison.csv
│
└── chroma_db*/                    # 🔄 Se generará al ejecutar
```

### Decisiones de Diseño

1. **LLM:** Google Gemini 2.0 Flash Exp (API gratuita, rápida)
2. **Embeddings:** HuggingFace sentence-transformers/all-mpnet-base-v2 (local, sin costos)
3. **Vector Store:** ChromaDB (persistente, eficiente)
4. **Framework:** LangChain (estándar de la industria)

### Técnicas Implementadas

**Fragmentación:**
- Recursive Character Splitting
- Character Splitting
- Semantic Chunking
- Markdown Header Splitting

**Transformaciones de Consultas:**
- Multi-Query (5 variaciones de cada consulta)
- RAG Fusion (múltiples consultas + re-ranking)
- Descomposición en sub-preguntas
- Step-back prompting
- HyDE (Hypothetical Document Embeddings)

**Recuperación Avanzada:**
- Variación de k documentos (3, 5, 10)
- Re-ranking por scores
- Filtrado por relevancia
- Fusión de resultados con RRF

**Evaluación:**
- Correctness: ¿Respuesta factualmente correcta?
- Relevance: ¿Respuesta relevante a la pregunta?
- Grounding: ¿Respuesta basada en documentos?
- Retrieval Relevance: ¿Documentos recuperados relevantes?

### Próximos Pasos

1. ⏳ **Configurar API Key de Gemini**
   ```bash
   # Obtener en: https://makersuite.google.com/app/apikey
   export GOOGLE_API_KEY='tu-api-key'
   ```

2. ⏳ **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. ⏳ **Ejecutar pipeline completo**
   ```bash
   python run_pipeline.py
   ```
   
   O por fases:
   ```bash
   # Solo baseline (más rápido)
   python run_baseline.py
   
   # Solo experimentos (requiere baseline)
   python run_experiments.py
   ```

### Estimación de Tiempos

- **Baseline (con generación de dataset):** ~30-45 minutos
- **Experimentos (25 configuraciones):** ~1-2 horas
- **Total pipeline completo:** ~2-3 horas

*Tiempos estimados dependen de conexión a internet y CPU*

---

## Notas Técnicas

### Optimizaciones Implementadas

1. **Checkpoint system:** Los resultados se guardan incrementalmente
2. **Reuso de datasets:** El testset sintético se genera una vez y se reutiliza
3. **Embeddings locales:** No hay costos por embeddings
4. **Sampling inteligente:** Para técnicas costosas, se usa muestra del testset

### Limitaciones Conocidas

1. **Rate limits de Gemini:** API gratuita tiene límites, el script maneja errores gracefully
2. **Primera ejecución lenta:** Descarga de modelos de embeddings (~500MB)
3. **Memoria:** ChromaDB en memoria puede crecer con muchos documentos

### Resolución de Problemas

**Error: GOOGLE_API_KEY not found**
```bash
export GOOGLE_API_KEY='tu-api-key'
# O crear archivo .env con la key
```

**Error: Module not found**
```bash
pip install -r requirements.txt
```

**Error: Out of memory**
- Reducir número de PDFs procesados en `load_documents()`
- Usar chunks más grandes
- Ejecutar experimentos en lotes más pequeños

---

**Última actualización:** 2025-11-24

