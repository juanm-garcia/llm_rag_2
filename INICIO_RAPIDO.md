# 🚀 Inicio Rápido - Trabajo Práctico Final RAG

Este archivo te guía para ejecutar el proyecto en **3 pasos simples**.

---

## ✅ Estado del Proyecto

**TODO LO NECESARIO YA ESTÁ IMPLEMENTADO Y LISTO PARA EJECUTAR**

Has completado la **implementación** del proyecto. Ahora solo necesitas **ejecutarlo**.

### ✨ Lo que ya tienes:

- ✅ Sistema RAG completo con Gemini
- ✅ Generador de datasets sintéticos
- ✅ 4 métricas de evaluación implementadas
- ✅ 25+ experimentos diferentes programados
- ✅ Scripts de ejecución automatizados
- ✅ Base de conocimiento Greenpeace (296 PDFs + 37 MDs)

---

## 📋 3 Pasos para Completar el TP

### Paso 1: Configurar API Key de Gemini (2 minutos)

1. **Obtener API Key gratuita:**
   - Ve a: https://makersuite.google.com/app/apikey
   - Inicia sesión con tu cuenta Google
   - Crea una nueva API key
   - Copia la key

2. **Configurar la key:**

   **Opción A - Archivo .env (Recomendado):**
   ```bash
   # Copia el archivo de ejemplo
   cp .env.example .env
   
   # Edita .env y pega tu API key
   # GOOGLE_API_KEY=tu-api-key-aqui
   ```

   **Opción B - Variable de entorno:**
   ```bash
   # Windows PowerShell
   $env:GOOGLE_API_KEY="tu-api-key-aqui"
   
   # Windows CMD
   set GOOGLE_API_KEY=tu-api-key-aqui
   
   # Linux/Mac
   export GOOGLE_API_KEY="tu-api-key-aqui"
   ```

### Paso 2: Instalar Dependencias (5-10 minutos)

```bash
# Asegúrate de estar en el directorio del proyecto
cd itba_llm_rag

# Instala todas las dependencias
pip install -r requirements.txt
```

**Nota:** La primera ejecución descargará el modelo de embeddings (~500MB). Esto es normal.

### Paso 2.5: Verificar Configuración (1 minuto) ⭐ RECOMENDADO

Antes de ejecutar el pipeline completo, verifica que todo esté configurado:

```bash
python test_config.py
```

Este script verifica:
- ✅ Archivo .env existe y está correcto
- ✅ API Key se carga correctamente
- ✅ Todas las dependencias instaladas
- ✅ Conexión con Gemini funciona
- ✅ Documentos de Greenpeace disponibles

Si ves "✅ CONFIGURACIÓN VERIFICADA CORRECTAMENTE", ¡estás listo!

**⚠️ Si hay errores:**
- Lee el output del script (te dice exactamente qué está mal)
- Consulta: `TROUBLESHOOTING_API_KEY.md`

### Paso 3: Ejecutar el Pipeline (2-4 horas)

Tienes **3 opciones**:

#### Opción 1: TODO DE UNA VEZ (Recomendado para dejar corriendo)

```bash
python run_pipeline.py
```

✅ Ejecuta todo automáticamente de principio a fin:
- Carga documentos
- Genera 75+ preguntas sintéticas
- Evalúa baseline
- Ejecuta 25 experimentos
- Genera reporte comparativo

⏱️ Tiempo estimado: 2-4 horas

#### Opción 2: SOLO BASELINE (Más rápido para testing)

```bash
python run_baseline.py
```

✅ Útil para:
- Verificar que todo funciona
- Ver resultados rápidamente
- Ajustar configuraciones antes de los experimentos

⏱️ Tiempo estimado: 30-45 minutos

Luego, si los resultados te satisfacen:
```bash
python run_experiments.py
```

#### Opción 3: PASO A PASO (Máximo control)

```python
# En Python o Jupyter notebook
from trabajo_final_rag import RAGSystem, TestsetGenerator, RAGEvaluator

# Crear sistema RAG
rag = RAGSystem()

# Cargar documentos
docs = rag.load_documents("greenpeace/docs")
fragments = rag.split_documents(docs, chunk_size=1000, chunk_overlap=200)
rag.index(fragments)

# Probar una consulta
answer = rag.answer("What is climate change?")
print(answer)

# ... resto del código según necesites
```

---

## 📊 Resultados

Una vez completada la ejecución, encontrarás:

### Carpeta `results/`

```
results/
├── testset.json                   # 75+ preguntas generadas
├── baseline_results.json          # Métricas del baseline
├── experiment_*.json              # Resultados de cada experimento
└── comparison.csv                 # ⭐ TABLA COMPARATIVA FINAL
```

### Ver Resultados

```python
import pandas as pd

# Cargar tabla comparativa
df = pd.read_csv('results/comparison.csv')

# Ver mejores configuraciones
print(df.nlargest(5, 'correctness'))
print(df.nlargest(5, 'relevance'))

# Estadísticas
print(df.describe())
```

---

## 🔍 Qué Hace Cada Experimento

El proyecto ejecuta **25 experimentos** organizados en grupos:

### 1. Fragmentación (5 experimentos)
- chunk_size pequeño (500), mediano (1000), grande (1500)
- Fragmentación semántica
- Fragmentación por headers Markdown

### 2. Variación de k (3 experimentos)
- k=3, k=5, k=10 documentos recuperados

### 3. Transformaciones de Consultas (2 experimentos)
- Multi-Query: genera 5 versiones de cada pregunta
- RAG Fusion: múltiples consultas + re-ranking

### 4. Combinaciones (3+ experimentos)
- Mejores técnicas combinadas
- chunk_size + k optimizados
- semantic + multi-query

### Cada experimento mide:
- ✅ **Correctness:** ¿La respuesta es correcta?
- ✅ **Relevance:** ¿La respuesta es relevante?
- ✅ **Grounding:** ¿La respuesta está fundamentada en los docs?
- ✅ **Retrieval Relevance:** ¿Los docs recuperados son relevantes?

---

## ⚡ Tips para una Ejecución Exitosa

### 1. Conexión a Internet Estable
- El proyecto usa la API de Gemini (requiere internet)
- Si se corta, el script guarda progreso y puedes continuar

### 2. Dejar Correr en Background
```bash
# Linux/Mac - ejecutar en background
nohup python run_pipeline.py > output.log 2>&1 &

# Windows - simplemente deja la ventana abierta
python run_pipeline.py
```

### 3. Monitorear Progreso
- El script imprime progreso cada 10 preguntas
- Los resultados se guardan incrementalmente
- Puedes revisar `results/` en cualquier momento

### 4. Si se Interrumpe
```bash
# El progreso está guardado, puedes continuar:
python run_experiments.py  # Si el baseline ya terminó
```

---

## 🆘 Problemas Comunes

### Error: "429 Resource Exhausted" o "Quota Exceeded"

✅ **YA RESUELTO**: El proyecto ahora usa `gemini-1.5-flash` (tier gratuito)

Si aún ves este error:
- Espera 1-2 minutos (los límites se resetean cada minuto)
- Tu API key puede estar en tier restrictivo
- Genera una nueva key en: https://makersuite.google.com/app/apikey

📖 Más info: Ver `MODELOS_GEMINI_GRATIS.md`

### Error: "GOOGLE_API_KEY not found"
```bash
# Verifica que la variable esté configurada
echo $GOOGLE_API_KEY  # Linux/Mac
echo %GOOGLE_API_KEY%  # Windows CMD
$env:GOOGLE_API_KEY   # Windows PowerShell
```

### Error: "Module not found"
```bash
# Reinstala dependencias
pip install -r requirements.txt --upgrade
```

### Error: "Rate limit exceeded"
- La API gratuita de Gemini tiene límites
- El script espera automáticamente y reintenta
- Si persiste, espera unos minutos y continúa

### Proceso muy lento
- **Normal en primera ejecución** (descarga modelos)
- Ejecuciones posteriores son más rápidas
- Considera reducir número de PDFs en `load_documents()` para testing

---

## 📝 Documentación Completa

- **README.md** - Documentación técnica completa
- **JOURNAL.md** - Log detallado del desarrollo
- **consigna.txt** - Requisitos originales del TP

---

## 🎯 Checklist Final

Antes de entregar el TP, verifica:

- [ ] Pipeline ejecutado completamente (sin errores)
- [ ] `results/comparison.csv` generado
- [ ] Al menos 75 preguntas en `results/testset.json`
- [ ] Baseline + 10+ experimentos ejecutados
- [ ] Métricas calculadas para todos los experimentos
- [ ] README.md revisado y actualizado
- [ ] JOURNAL.md documentado

---

## ✨ ¡Listo para Empezar!

```bash
# 1. Configura tu API key (ver Paso 1)
# 2. Instala dependencias
pip install -r requirements.txt

# 3. Ejecuta el pipeline
python run_pipeline.py

# 4. Ve a tomar un café ☕ (o dos ☕☕)
# El proceso tomará unas horas pero es automático
```

**¡Éxito con tu TP!** 🚀

---

*Última actualización: 2025-11-24*

