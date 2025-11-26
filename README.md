# Trabajo Práctico Final - Sistema RAG con Greenpeace Research

**Maestría en Data Science - ITBA**  
**Alumno:** Juan  
**Fecha:** Noviembre 2025

---

## 📋 Descripción del Proyecto

Este proyecto desarrolla y evalúa un sistema RAG (Retrieval Augmented Generation) sobre la base de conocimiento de Greenpeace Research. Se implementan múltiples estrategias de fragmentación, recuperación y transformación de consultas, evaluando cada configuración con métricas estandarizadas.

### Objetivos

1. ✅ Cargar y procesar 300+ documentos de Greenpeace (PDFs y Markdowns)
2. ✅ Generar dataset sintético con 75+ preguntas para evaluación
3. ✅ Evaluar sistema RAG baseline
4. ✅ Implementar 5+ nuevas funcionalidades
5. ✅ Realizar 25+ experimentos comparativos

### Métricas de Evaluación

- **Correctness** (Correctitud): ¿La respuesta es factualmente correcta?
- **Relevance** (Relevancia): ¿La respuesta es relevante a la pregunta?
- **Grounding** (Fundamentación): ¿La respuesta está basada en los documentos?
- **Retrieval Relevance** (Relevancia de Recuperación): ¿Los documentos recuperados son relevantes?

---

## 🚀 Setup e Instalación

### Requisitos Previos

- Python 3.10 o superior
- API Key de Google Gemini (gratuita)

### Instalación

1. **Clonar el repositorio**
```bash
git clone <repo-url>
cd itba_llm_rag
```

2. **Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar API Key**
```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env y agregar tu GOOGLE_API_KEY
# Obtén tu key gratis en: https://makersuite.google.com/app/apikey
```

---

## 📂 Estructura del Proyecto

```
itba_llm_rag/
├── trabajo_final_rag.py          # Script principal con todas las clases
├── run_pipeline.py                # Ejecuta el pipeline completo
├── run_baseline.py                # Solo evalúa baseline
├── run_experiments.py             # Ejecuta todos los experimentos
├── requirements.txt               # Dependencias del proyecto
├── JOURNAL.md                     # Documentación paso a paso
├── README.md                      # Este archivo
│
├── greenpeace/                    # Base de conocimiento
│   ├── docs/                      # 296 PDFs + 37 MDs
│   └── greenpeace.csv             # Metadata
│
├── results/                       # Resultados generados (git-ignored)
│   ├── testset.json               # Dataset sintético
│   ├── baseline_results.json      # Resultados baseline
│   ├── experiment_*.json          # Resultados de experimentos
│   └── comparison.csv             # Tabla comparativa final
│
└── chroma_db/                     # Vector store (git-ignored)
```

---

## 🎯 Uso

### Opción 1: Pipeline Completo (Recomendado)

Ejecuta todo el proceso de principio a fin:

```bash
python run_pipeline.py
```

Este script:
1. Carga documentos de Greenpeace
2. Crea sistema RAG baseline
3. Genera dataset sintético (75+ preguntas)
4. Evalúa baseline
5. Ejecuta 25 experimentos
6. Genera reporte comparativo

**Nota:** El proceso completo puede tomar 2-4 horas dependiendo de tu conexión.

### Opción 2: Ejecución por Fases

Si prefieres ejecutar por etapas:

```bash
# 1. Solo baseline (más rápido para testing)
python run_baseline.py

# 2. Solo experimentos (requiere que baseline esté listo)
python run_experiments.py

# 3. Análisis de resultados (genera gráficos e informe)
python analisis_resultados.py
```

---

## 🧪 Experimentos Implementados

### 1. Fragmentación (5 experimentos)
- Recursive: chunk_size=500, overlap=50
- Recursive: chunk_size=1000, overlap=100
- Recursive: chunk_size=1500, overlap=150
- Semantic chunking (percentile 95)
- Markdown headers + Recursive

### 2. Recuperación - Variación k (3 experimentos)
- k=3 documentos
- k=5 documentos
- k=10 documentos

### 3. Transformaciones de Consultas (5 experimentos)
- Multi-Query (5 variaciones)
- RAG Fusion
- Descomposición individual
- Descomposición recursiva
- Step-back prompting

### 4. HyDE (2 experimentos)
- HyDE básico
- HyDE + Multi-Query

### 5. Re-ranking y Filtrado (3 experimentos)
- Re-ranking por scores
- Filtrado por threshold de relevancia
- RAG Fusion con re-ranking

### 6. Combinaciones (7 experimentos)
- Semantic chunking + k=5
- Semantic chunking + Multi-Query
- chunk_size=1000 + RAG Fusion + k=5
- Markdown headers + Step-back + k=10
- chunk_size=500 + HyDE + k=3
- Filtrado + Re-ranking + k=10
- **Best combination**: Mejores técnicas identificadas

**Total: 25 experimentos**

---

## 📊 Resultados

Los resultados se guardan automáticamente en la carpeta `results/`:

- `testset.json`: Dataset sintético generado
- `baseline_results.json`: Métricas del sistema base
- `experiment_*.json`: Resultados detallados de cada experimento
- `comparison.csv`: Tabla comparativa de todos los experimentos

### Visualización de Resultados

**Opción 1: Análisis Automático (Recomendado)**

```bash
# Genera gráficos, estadísticas e informe completo
python analisis_resultados.py
```

Esto genera:
- `results/metrics_comparison.png` - Comparación visual de todas las métricas
- `results/correlation_heatmap.png` - Heatmap de correlaciones
- `results/k_comparison.png` - Impacto del valor de k
- `results/INFORME_RESULTADOS.md` - Informe completo en Markdown

**Opción 2: Análisis Manual**

```python
import pandas as pd

# Cargar tabla comparativa
df = pd.read_csv('results/comparison.csv')

# Ver mejores configuraciones por métrica
print(df.nlargest(5, 'correctness'))
print(df.nlargest(5, 'relevance'))

# Estadísticas generales
print(df.describe())
```

---

## 🛠️ Tecnologías Utilizadas

- **LLM:** Google Gemini 1.5 Flash (API gratuita, tier sin tarjeta)
- **Embeddings:** HuggingFace sentence-transformers/all-mpnet-base-v2 (local)
- **Vector Store:** ChromaDB
- **Framework:** LangChain
- **Document Processing:** PyPDF, UnstructuredMarkdown

---

## 📝 Documentación Adicional

- **JOURNAL.md**: Documentación detallada paso a paso del proceso
- **consigna.txt**: Requisitos originales del trabajo práctico
- Archivos 02-07: Scripts de clase con funcionalidades reutilizadas

---

## 🔍 Funcionalidades Destacadas

### Generación Sintética de Datasets
- Genera preguntas automáticamente a partir de contextos
- Valida groundedness (qué tan bien se puede responder con el contexto)
- Filtra preguntas de baja calidad
- Genera respuestas ground truth

### Sistema RAG Configurable
- Múltiples estrategias de fragmentación
- Diferentes técnicas de recuperación
- Transformaciones avanzadas de consultas
- Re-ranking y filtrado dinámico

### Evaluación Robusta
- 4 métricas complementarias
- Evaluación automática con LLM
- Explicaciones de cada calificación
- Agregación estadística

---

## 🚧 Limitaciones y Trabajo Futuro

### Limitaciones Actuales
- Limitado a 50 PDFs para pruebas iniciales (ajustable)
- Dependencia de API de Gemini (requiere conexión)
- Embeddings locales pueden ser lentos en primera ejecución

### Mejoras Futuras
- Implementar re-rankers especializados (Cohere, etc.)
- Agregar más estrategias de chunking
- Implementar caching de resultados
- Agregar interfaz web interactiva
- Soporte para más formatos de documentos

---

## 👥 Contacto

Para preguntas o consultas sobre este proyecto:
- Email: [tu-email]
- GitHub: [tu-github]

---

## 📄 Licencia

Este proyecto es parte de un trabajo académico para la Maestría en Data Science del ITBA.

---

**Última actualización:** Noviembre 2025

