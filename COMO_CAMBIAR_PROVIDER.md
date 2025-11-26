# 🔄 Cómo Cambiar entre Groq y Gemini

El proyecto está configurado para ser **flexible** y poder usar tanto **Groq** como **Gemini** como proveedor de LLM.

---

## ⚙️ Configuración Actual (Por Defecto)

**Provider:** Groq  
**Modelo:** `llama-3.3-70b-versatile`

**¿Por qué Groq?**
- ✅ 30 requests/minuto (vs 15 de Gemini)
- ✅ Sin restricciones geográficas conocidas
- ✅ Muy rápido
- ✅ 100% gratuito sin tarjeta

---

## 🔑 Paso 1: Configurar API Keys

### Para Groq (Actual):
```bash
# En tu archivo .env
GROQ_API_KEY=tu-groq-api-key-aqui
```

Obtén tu key en: https://console.groq.com/

### Para Gemini (Alternativa):
```bash
# En tu archivo .env
GOOGLE_API_KEY=tu-google-api-key-aqui
```

Obtén tu key en: https://makersuite.google.com/app/apikey

---

## 🔧 Paso 2: Cambiar el Provider en el Código

### Opción A: Cambiar en `run_baseline.py`

**Busca esta sección (líneas ~43-59):**

```python
# Configuración del LLM - Cambia aquí para usar otro proveedor
# Groq (por defecto - recomendado):
rag_system = RAGSystem(
    llm_model="llama-3.3-70b-versatile",
    llm_provider="groq",
    embedding_model="sentence-transformers/all-mpnet-base-v2",
    collection_name="greenpeace_baseline",
    persist_directory="./chroma_db_baseline"
)

# Para usar Gemini en su lugar, comenta lo anterior y descomenta esto:
# rag_system = RAGSystem(
#     llm_model="gemini-flash-latest",
#     llm_provider="google_genai",
#     embedding_model="sentence-transformers/all-mpnet-base-v2",
#     collection_name="greenpeace_baseline",
#     persist_directory="./chroma_db_baseline"
# )
```

**Para cambiar a Gemini:**
1. Comenta las líneas de Groq (agrega `#` al inicio)
2. Descomenta las líneas de Gemini (quita los `#`)

**También cambia en:**
- Líneas ~95-98 (TestsetGenerator)
- Líneas ~119-122 (RAGEvaluator)
- Líneas ~135-137 (configuración metadata)

### Opción B: Cambiar Programáticamente

Si usas el código directamente en Python:

```python
from trabajo_final_rag import RAGSystem

# Usar Groq
rag = RAGSystem(
    llm_model="llama-3.3-70b-versatile",
    llm_provider="groq"
)

# O usar Gemini
rag = RAGSystem(
    llm_model="gemini-flash-latest",
    llm_provider="google_genai"
)
```

---

## 📋 Modelos Disponibles

### Groq (Recomendados):
```python
llm_model = "llama-3.3-70b-versatile"   # ⭐ Mejor equilibrio
llm_model = "llama-3.1-70b-versatile"   # Alternativa estable
llm_model = "mixtral-8x7b-32768"        # Más rápido
```

Lista completa: https://console.groq.com/docs/models

### Gemini (Alternativos):
```python
llm_model = "gemini-flash-latest"       # Alias genérico (recomendado)
llm_model = "gemini-pro-latest"         # Más potente pero más lento
```

Lista completa: https://ai.google.dev/gemini-api/docs/models

---

## ✅ Verificar que Funciona

Después de cambiar, verifica con:

```bash
python test_config.py
```

Deberías ver:
```
✅ Conexión exitosa!
   Provider: groq  # o google_genai
```

---

## 🔄 Cambiar en Todos los Scripts

Si quieres cambiar el provider en **todos** los scripts del proyecto:

### Archivos a modificar:

1. **`run_baseline.py`**
   - Línea ~43: RAGSystem
   - Línea ~95: TestsetGenerator
   - Línea ~119: RAGEvaluator
   - Línea ~135: metadata config

2. **`run_experiments.py`**
   - Línea ~47: RAGSystem (dentro de run_experiment)
   - Línea ~108: init_chat_model (multi-query)
   - Línea ~211: init_chat_model (rag-fusion)
   - Línea ~447: RAGEvaluator
   - Línea ~470: base_rag
   - Líneas ~358, 367, 376, etc: Todas las configs de experimentos

3. **`test_config.py`**
   - El script detecta automáticamente qué provider usar basado en las API keys disponibles

---

## 💡 Tips

### Usar Ambos Simultáneamente (Avanzado):

Puedes tener ambas API keys configuradas y elegir cuál usar por script:

```python
# En un experimento usar Groq
rag_groq = RAGSystem(
    llm_model="llama-3.3-70b-versatile",
    llm_provider="groq"
)

# En otro experimento usar Gemini
rag_gemini = RAGSystem(
    llm_model="gemini-flash-latest",
    llm_provider="google_genai"
)
```

### Comparar Resultados:

Puedes ejecutar el mismo experimento con ambos providers y comparar:

```bash
# 1. Con Groq (configuración actual)
python run_baseline.py

# 2. Cambiar a Gemini en el código
# 3. Ejecutar de nuevo
python run_baseline.py

# 4. Comparar results/baseline_results.json
```

---

## 🆘 Problemas Comunes

### Error: "Module langchain_groq not found"
```bash
pip install langchain-groq
```

### Error: "API key not found"
Verifica tu archivo `.env`:
```bash
# Ver si existe
cat .env  # Linux/Mac
type .env  # Windows

# Debe contener (sin comillas, sin espacios):
GROQ_API_KEY=gsk_...
```

### Error: "429 Rate limit"
- **Groq:** Espera 1 minuto (30 RPM)
- **Gemini:** Espera 1 minuto (15 RPM)

---

## 📊 Comparación de Providers

| Aspecto | Groq | Gemini |
|---------|------|--------|
| **Velocidad** | ⚡⚡⚡⚡ Muy rápido | ⚡⚡⚡ Rápido |
| **RPM Gratis** | 30 | 15 |
| **Setup** | Fácil | Fácil |
| **Restricciones** | Menos | Puede tener por región |
| **Modelos** | Llama, Mixtral | Gemini |
| **Recomendado para** | Este proyecto ⭐ | Si Groq falla |

---

**Última actualización:** 2025-11-24  
**Provider por defecto:** Groq

