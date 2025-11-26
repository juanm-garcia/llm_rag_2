# 🔧 Troubleshooting - Problemas con API Key de Gemini

## ❌ Error: "Failed to initialize credentials" o similar

Si obtienes un error relacionado con credenciales al ejecutar `run_baseline.py`, sigue esta guía.

---

## ✅ Solución Paso a Paso

### Paso 1: Verificar que tienes el archivo .env

```bash
# En el directorio del proyecto, verifica:
ls -la .env        # Linux/Mac
dir .env           # Windows CMD
ls .env            # Windows PowerShell
```

**¿No existe el archivo?** → Créalo:

```bash
# Copia el template
cp .env.example .env      # Linux/Mac
copy .env.example .env    # Windows
```

### Paso 2: Verificar el contenido del archivo .env

Abre el archivo `.env` con un editor de texto. Debe contener:

```
GOOGLE_API_KEY=AIzaSy...tu-key-completa-aqui
```

**⚠️ IMPORTANTE - Errores Comunes:**

❌ **MAL** - Con espacios:
```
GOOGLE_API_KEY = AIzaSy...
```

✅ **BIEN** - Sin espacios:
```
GOOGLE_API_KEY=AIzaSy...
```

---

❌ **MAL** - Con comillas:
```
GOOGLE_API_KEY="AIzaSy..."
GOOGLE_API_KEY='AIzaSy...'
```

✅ **BIEN** - Sin comillas:
```
GOOGLE_API_KEY=AIzaSy...
```

---

❌ **MAL** - Con línea vacía al inicio:
```

GOOGLE_API_KEY=AIzaSy...
```

✅ **BIEN** - Directo:
```
GOOGLE_API_KEY=AIzaSy...
```

### Paso 3: Obtener una API Key válida

1. Ve a: https://makersuite.google.com/app/apikey
2. Inicia sesión con tu cuenta Google
3. Click en "Create API Key"
4. Copia la key COMPLETA (suele tener ~39 caracteres)
5. Pégala en tu archivo `.env`

**Formato típico de una API Key de Gemini:**
```
AIzaSyABC123def456GHI789jklMNO012pqrSTU345vwxYZ
```
- Comienza con `AIza`
- Tiene aproximadamente 39 caracteres
- Contiene letras mayúsculas, minúsculas y números

### Paso 4: Ejecutar el script de verificación

```bash
python test_config.py
```

Este script te dirá exactamente qué está mal.

Si ves:
```
✅ GOOGLE_API_KEY cargada correctamente
✅ Conexión exitosa con Gemini!
```

¡Estás listo! Ahora sí puedes ejecutar:
```bash
python run_baseline.py
```

---

## 🔍 Diagnóstico Manual

Si el script de verificación no funciona, prueba esto en Python:

```python
# test_manual.py
import os
from dotenv import load_dotenv

# Cargar .env
load_dotenv()

# Verificar
api_key = os.getenv("GOOGLE_API_KEY")

if api_key:
    print(f"✅ API Key encontrada")
    print(f"   Longitud: {len(api_key)} caracteres")
    print(f"   Comienza con: {api_key[:4]}")
    print(f"   Termina con: {api_key[-4:]}")
else:
    print("❌ API Key NO encontrada")
    
    # Verificar archivo .env
    import pathlib
    env_path = pathlib.Path(".env")
    if env_path.exists():
        print("   Archivo .env existe")
        with open(env_path) as f:
            content = f.read()
            if "GOOGLE_API_KEY" in content:
                print("   Contiene GOOGLE_API_KEY")
                # Mostrar la línea (censurada)
                for line in content.split('\n'):
                    if line.startswith('GOOGLE_API_KEY'):
                        print(f"   Línea encontrada: {line[:20]}...")
            else:
                print("   NO contiene GOOGLE_API_KEY")
    else:
        print("   Archivo .env NO existe")
```

Ejecuta:
```bash
python test_manual.py
```

---

## 💡 Soluciones Alternativas

### Opción A: Variable de entorno directa (Sin .env)

Si el archivo `.env` no funciona, exporta la variable directamente:

**Windows PowerShell:**
```powershell
$env:GOOGLE_API_KEY="AIzaSy...tu-key-aqui"
python run_baseline.py
```

**Windows CMD:**
```cmd
set GOOGLE_API_KEY=AIzaSy...tu-key-aqui
python run_baseline.py
```

**Linux/Mac:**
```bash
export GOOGLE_API_KEY="AIzaSy...tu-key-aqui"
python run_baseline.py
```

**⚠️ Nota:** Debes hacer esto en la MISMA terminal donde ejecutas el script.

### Opción B: Hardcodear temporalmente (Solo para testing)

**⚠️ NO RECOMENDADO para producción, pero útil para debug:**

Edita `trabajo_final_rag.py` y justo después de los imports, agrega:

```python
# TEMPORAL - Solo para testing
os.environ["GOOGLE_API_KEY"] = "AIzaSy...tu-key-aqui"
```

Luego ejecuta:
```bash
python run_baseline.py
```

**🔒 IMPORTANTE:** NO hagas commit de este cambio a Git. Bórralo después de verificar que funciona.

---

## 🐛 Problemas Específicos

### Error: "API key not valid"

✅ **Solución:**
1. Verifica que la key sea correcta (cópiala de nuevo)
2. Verifica que no tenga espacios al inicio o al final
3. Genera una nueva key en: https://makersuite.google.com/app/apikey

### Error: "python-dotenv not installed"

✅ **Solución:**
```bash
pip install python-dotenv
```

### Error: "Module 'langchain_google_genai' not found"

✅ **Solución:**
```bash
pip install -r requirements.txt
```

### El archivo .env existe pero no se carga

✅ **Solución:**
1. Verifica que el archivo se llame exactamente `.env` (no `env.txt` ni `.env.txt`)
2. Verifica que esté en el directorio raíz del proyecto (mismo nivel que `run_baseline.py`)
3. Verifica que tenga la línea correcta sin espacios ni comillas

---

## 📞 Última Opción: Verificación Completa

Si nada funciona, ejecuta este script de diagnóstico completo:

```python
# diagnostico_completo.py
import os
import sys
from pathlib import Path

print("\n" + "="*60)
print("DIAGNÓSTICO COMPLETO")
print("="*60)

# 1. Directorio actual
print(f"\n1. Directorio actual:")
print(f"   {os.getcwd()}")

# 2. Archivo .env
print(f"\n2. Archivo .env:")
env_path = Path(".env")
print(f"   Existe: {env_path.exists()}")
if env_path.exists():
    print(f"   Tamaño: {env_path.stat().st_size} bytes")
    with open(env_path) as f:
        lines = f.readlines()
        print(f"   Líneas: {len(lines)}")
        for i, line in enumerate(lines, 1):
            if "GOOGLE_API_KEY" in line:
                print(f"   Línea {i}: {line[:30]}... (censurado)")

# 3. Variables de entorno
print(f"\n3. Variables de entorno:")
print(f"   GOOGLE_API_KEY en env: {'GOOGLE_API_KEY' in os.environ}")

# 4. Intentar cargar con dotenv
print(f"\n4. Cargando con dotenv:")
try:
    from dotenv import load_dotenv
    result = load_dotenv(verbose=True, override=True)
    print(f"   load_dotenv() retornó: {result}")
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        print(f"   ✅ API Key cargada: {len(api_key)} caracteres")
    else:
        print(f"   ❌ API Key NO cargada")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 5. Python version
print(f"\n5. Versión de Python:")
print(f"   {sys.version}")

print("\n" + "="*60)
```

Ejecuta:
```bash
python diagnostico_completo.py
```

Y envía el output para ayudarte mejor.

---

## ✅ Checklist Final

Antes de ejecutar `run_baseline.py`, verifica:

- [ ] Tienes una API key válida de Gemini
- [ ] El archivo `.env` existe en el directorio raíz
- [ ] La línea es: `GOOGLE_API_KEY=tu-key` (sin espacios, sin comillas)
- [ ] `python test_config.py` muestra ✅ en todo
- [ ] `pip install -r requirements.txt` está ejecutado

Si todos los checkboxes están marcados, ejecuta:
```bash
python run_baseline.py
```

---

**Última actualización:** 2025-11-24

