# 🆓 Modelos Gemini Gratuitos - Guía Completa

## ✅ El Problema Resuelto

**Error anterior:**
```
429 Resource Exhausted - You exceeded your current quota
```

**Causa:** Estabas usando `gemini-2.0-flash-exp` (modelo experimental con límites muy restrictivos)

**Solución:** Ahora usamos `gemini-1.5-flash` (modelo gratuito estable)

---

## 🎯 Modelos Gemini Gratuitos (Sin Tarjeta de Crédito)

### ✅ Recomendados para este Proyecto

| Modelo | RPM Gratis* | Características | Recomendado para |
|--------|-------------|-----------------|------------------|
| **`gemini-1.5-flash`** ⭐ | 15 RPM | Rápido, equilibrado | **Este proyecto (DEFAULT)** |
| `gemini-1.5-flash-8b` | 15 RPM | Más rápido, más ligero | Testing rápido |
| `gemini-1.5-pro` | 2 RPM | Más potente, más lento | Solo si necesitas más calidad |

*RPM = Requests Per Minute (solicitudes por minuto)

### ❌ NO Recomendados (Requieren billing o son muy limitados)

| Modelo | Problema |
|--------|----------|
| ❌ `gemini-2.0-flash-exp` | Experimental, límites muy bajos |
| ❌ `gemini-pro` | Requiere billing habilitado |
| ❌ `gemini-ultra` | Requiere billing habilitado |

---

## 🔧 Ya Está Configurado

He actualizado **TODOS** los scripts del proyecto para usar `gemini-1.5-flash`:

- ✅ `trabajo_final_rag.py` (clases base)
- ✅ `run_baseline.py` (baseline)
- ✅ `run_experiments.py` (experimentos)
- ✅ `test_config.py` (verificación)

**No necesitas cambiar nada, solo ejecutar:**

```bash
python run_baseline.py
```

---

## 📊 Límites del Tier Gratuito

### Gemini 1.5 Flash (El que estamos usando)

```
✅ Sin tarjeta de crédito requerida
✅ 15 solicitudes por minuto (RPM)
✅ 1 millón de solicitudes por día
✅ Entrada: hasta 1 millón de tokens
✅ Salida: hasta 8,000 tokens por solicitud
```

**Es más que suficiente para este proyecto** 🎉

### ¿Qué significa 15 RPM?

- El script hace **~1-2 solicitudes por pregunta evaluada**
- Con 75 preguntas = ~150 solicitudes totales
- A 15 RPM, tardaría **~10 minutos** en las solicitudes
- Más tiempo de procesamiento local = **~30-45 minutos total**

**Perfectamente viable** ✅

---

## 🚀 Si Necesitas Más Velocidad

### Opción 1: Reducir el Dataset de Prueba (Más Rápido)

Edita `run_baseline.py`, línea ~104:

```python
# Cambiar de:
testset = generator.generate_testset(
    documents=sample_fragments,
    num_questions=75,  # ← Cambiar este número
    min_groundedness_score=4
)

# A (por ejemplo):
num_questions=30  # Más rápido para testing
```

### Opción 2: Usar Gemini 1.5 Flash 8B (Modelo Más Rápido)

Si quieres un modelo aún más rápido (pero un poco menos preciso):

```python
# En trabajo_final_rag.py, cambiar default de:
llm_model: str = "gemini-1.5-flash"

# A:
llm_model: str = "gemini-1.5-flash-8b"
```

### Opción 3: Habilitar Billing (No recomendado para este proyecto)

Si habilitas billing en Google Cloud:
- Límites aumentan mucho (1500 RPM)
- Sigue siendo gratis hasta cierto límite
- No es necesario para este proyecto

---

## 📝 Verificar que el Cambio Funcionó

```bash
# 1. Verifica la configuración
python test_config.py
```

Deberías ver:
```
✅ Conexión exitosa con Gemini!
```

Si ves el error 429 otra vez:

### Posibles Causas:

1. **Has hecho muchas solicitudes recientemente**
   - Espera 1 minuto y reintenta
   - Los límites se resetean cada minuto

2. **Tu API key tiene restricciones**
   - Ve a: https://makersuite.google.com/app/apikey
   - Genera una nueva API key
   - Reemplázala en tu `.env`

3. **Problemas con la región**
   - Algunos países tienen restricciones
   - Intenta con VPN si es necesario

---

## 🔄 Comparación de Modelos

### Para este Proyecto Específico:

| Aspecto | gemini-1.5-flash | gemini-1.5-flash-8b | gemini-1.5-pro |
|---------|------------------|---------------------|----------------|
| **Velocidad** | ⚡⚡⚡ Rápido | ⚡⚡⚡⚡ Muy rápido | ⚡⚡ Moderado |
| **Calidad** | ⭐⭐⭐⭐ Excelente | ⭐⭐⭐ Buena | ⭐⭐⭐⭐⭐ Mejor |
| **RPM Gratis** | 15 | 15 | 2 |
| **Tiempo estimado** | ~30-45 min | ~20-30 min | ~2-3 horas |
| **Recomendación** | ✅ **USAR ESTE** | Testing rápido | Solo si necesitas |

---

## 💡 Tips para Optimizar

### 1. Reducir Preguntas en Testing
```python
# Para pruebas rápidas, usa menos preguntas
num_questions=20  # En lugar de 75
```

### 2. Usar Muestra Pequeña de Documentos
```python
# En run_baseline.py, limitar PDFs procesados
pdf_files = list(docs_dir.glob("*.pdf"))[:10]  # Solo 10 PDFs
```

### 3. Testear con un Experimento Primero
```bash
# Solo baseline (más rápido)
python run_baseline.py

# Ver resultados antes de hacer todos los experimentos
```

---

## ✅ Resumen: Qué Cambió

### Antes (Problema):
```python
llm_model = "gemini-2.0-flash-exp"  # ❌ Experimental, límites bajos
```

### Ahora (Solución):
```python
llm_model = "gemini-1.5-flash"      # ✅ Estable, tier gratuito generoso
```

---

## 🎯 Siguiente Paso

Simplemente ejecuta:

```bash
python run_baseline.py
```

Si el error 429 persiste:
1. Espera 1-2 minutos (los límites se resetean)
2. Verifica tu API key: https://makersuite.google.com/app/apikey
3. Genera una nueva key si es necesario

---

## 📞 Más Información

- **Documentación oficial:** https://ai.google.dev/pricing
- **API Keys:** https://makersuite.google.com/app/apikey
- **Límites del tier gratuito:** https://ai.google.dev/pricing#1_5flash

---

**Última actualización:** 2025-11-24  
**Modelo configurado:** `gemini-1.5-flash` ✅

