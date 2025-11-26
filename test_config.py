#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de verificación de configuración.

Ejecuta este script para verificar que todo está configurado correctamente
antes de ejecutar el pipeline completo.
"""

import os
import sys
from pathlib import Path

print("\n" + "="*80)
print("VERIFICACIÓN DE CONFIGURACIÓN")
print("="*80)

# ============================================================================
# 1. Verificar archivo .env
# ============================================================================
print("\n1️⃣ Verificando archivo .env...")

env_file = Path(".env")
if env_file.exists():
    print("   ✅ Archivo .env encontrado")
    
    # Leer el contenido (sin mostrarlo completo por seguridad)
    with open(env_file, 'r') as f:
        content = f.read()
        if "GOOGLE_API_KEY" in content:
            print("   ✅ GOOGLE_API_KEY está en el archivo .env")
        else:
            print("   ❌ GOOGLE_API_KEY NO está en el archivo .env")
            print("   📝 Agrega esta línea a tu .env:")
            print("      GOOGLE_API_KEY=tu-api-key-aqui")
else:
    print("   ⚠️  Archivo .env NO encontrado")
    print("   📝 Crea un archivo .env con:")
    print("      GOOGLE_API_KEY=tu-api-key-aqui")

# ============================================================================
# 2. Cargar y verificar API Key
# ============================================================================
print("\n2️⃣ Cargando variables de entorno...")

try:
    from dotenv import load_dotenv
    load_dotenv()
    print("   ✅ python-dotenv instalado y funcionando")
except ImportError:
    print("   ❌ python-dotenv no está instalado")
    print("   📝 Instala con: pip install python-dotenv")
    sys.exit(1)

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("   ❌ GOOGLE_API_KEY no está cargada en las variables de entorno")
    print("\n   🔧 Soluciones:")
    print("      1. Verifica que tu archivo .env tenga: GOOGLE_API_KEY=tu-api-key")
    print("      2. No debe haber espacios: GOOGLE_API_KEY=AIza... (sin espacios)")
    print("      3. No uses comillas: GOOGLE_API_KEY=AIza... (no 'AIza...' ni \"AIza...\")")
    print("      4. El archivo .env debe estar en el directorio raíz del proyecto")
    print("\n   O exporta la variable manualmente:")
    print("      Windows PowerShell: $env:GOOGLE_API_KEY='tu-api-key'")
    print("      Windows CMD: set GOOGLE_API_KEY=tu-api-key")
    print("      Linux/Mac: export GOOGLE_API_KEY='tu-api-key'")
    sys.exit(1)
else:
    print(f"   ✅ GOOGLE_API_KEY cargada correctamente")
    print(f"      Longitud: {len(api_key)} caracteres")
    print(f"      Primeros 4: {api_key[:4]}...")
    print(f"      Últimos 4: ...{api_key[-4:]}")
    
    # Verificar formato básico
    if not api_key.startswith("AIza"):
        print("   ⚠️  ADVERTENCIA: Las API keys de Gemini suelen comenzar con 'AIza'")
        print("      Verifica que hayas copiado la key correcta")

# ============================================================================
# 3. Verificar dependencias críticas
# ============================================================================
print("\n3️⃣ Verificando dependencias críticas...")

required_packages = [
    ("langchain", "langchain"),
    ("langchain_google_genai", "langchain-google-genai"),
    ("langchain_chroma", "langchain-chroma"),
    ("langchain_huggingface", "langchain-huggingface"),
    ("chromadb", "chromadb"),
    ("sentence_transformers", "sentence-transformers"),
]

missing_packages = []

for package_import, package_name in required_packages:
    try:
        __import__(package_import)
        print(f"   ✅ {package_name}")
    except ImportError:
        print(f"   ❌ {package_name} NO está instalado")
        missing_packages.append(package_name)

if missing_packages:
    print(f"\n   ❌ Faltan {len(missing_packages)} paquetes")
    print("   📝 Instala con: pip install -r requirements.txt")
    sys.exit(1)

# ============================================================================
# 4. Test de conexión con Gemini
# ============================================================================
print("\n4️⃣ Probando conexión con API del LLM...")

# Detectar qué provider usar
groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GOOGLE_API_KEY")

if groq_key:
    print("   Usando: Groq (recomendado)")
    llm_provider = "groq"
    llm_model = "llama-3.3-70b-versatile"
elif gemini_key:
    print("   Usando: Google Gemini")
    llm_provider = "google_genai"
    llm_model = "gemini-flash-latest"
else:
    print("   ❌ No hay API key configurada")
    print("   Por favor configura GROQ_API_KEY o GOOGLE_API_KEY en tu .env")
    sys.exit(1)

try:
    from langchain.chat_models import init_chat_model
    
    print(f"   Inicializando modelo: {llm_model}...")
    model = init_chat_model(llm_model, model_provider=llm_provider)
    
    print("   Enviando mensaje de prueba...")
    response = model.invoke([{"role": "user", "content": "Hello, respond with just 'OK'"}])
    
    print(f"   ✅ Conexión exitosa!")
    print(f"      Provider: {llm_provider}")
    print(f"      Respuesta recibida: {response.content[:50]}")
    
except Exception as e:
    print(f"   ❌ Error conectando:")
    print(f"      {str(e)}")
    
    if "api_key" in str(e).lower() or "authentication" in str(e).lower() or "credentials" in str(e).lower():
        print("\n   🔧 Problema con la API Key:")
        if llm_provider == "groq":
            print("      1. Verifica que tu GROQ_API_KEY sea válida")
            print("      2. Obtén una nueva en: https://console.groq.com/")
        else:
            print("      1. Verifica que tu GOOGLE_API_KEY sea válida")
            print("      2. Obtén una nueva en: https://makersuite.google.com/app/apikey")
        print("      3. Verifica que no haya espacios ni comillas extra en el .env")
        print("      4. Asegúrate de que la key esté activa")
    
    sys.exit(1)

# ============================================================================
# 5. Verificar estructura de directorios
# ============================================================================
print("\n5️⃣ Verificando estructura de directorios...")

greenpeace_dir = Path("greenpeace/docs")
if greenpeace_dir.exists():
    pdf_count = len(list(greenpeace_dir.glob("*.pdf")))
    md_count = len(list(greenpeace_dir.glob("*.md")))
    print(f"   ✅ Carpeta greenpeace/docs encontrada")
    print(f"      PDFs: {pdf_count}")
    print(f"      Markdowns: {md_count}")
    
    if pdf_count == 0 and md_count == 0:
        print("   ⚠️  No se encontraron documentos")
else:
    print("   ❌ Carpeta greenpeace/docs NO encontrada")
    sys.exit(1)

# ============================================================================
# RESUMEN FINAL
# ============================================================================
print("\n" + "="*80)
print("✅ CONFIGURACIÓN VERIFICADA CORRECTAMENTE")
print("="*80)

print("\n🎉 ¡Todo está listo para ejecutar el pipeline!")
print("\n📝 Próximos pasos:")
print("   1. python run_baseline.py        # Solo baseline (~30-45 min)")
print("   2. python run_pipeline.py        # Pipeline completo (~2-4 horas)")
print("\n💡 Tip: Empieza con run_baseline.py para probar más rápido")

print("\n" + "="*80)

