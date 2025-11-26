#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verificar el estado de la cuota de Gemini"""

import os
from dotenv import load_dotenv
load_dotenv()

import google.generativeai as genai

api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

print("\n" + "="*80)
print("VERIFICACIÓN DE CUOTA GEMINI")
print("="*80)

print(f"\n✅ API Key: {api_key[:4]}...{api_key[-4:]}")

# Intentar una llamada simple con el SDK directo
print("\n🧪 Probando llamada directa a la API de Gemini...")
print("   (Esto nos dirá el error exacto)\n")

try:
    model = genai.GenerativeModel('gemini-flash-latest')
    response = model.generate_content("Say OK")
    print(f"✅ ¡FUNCIONA! La API responde correctamente")
    print(f"   Respuesta: {response.text}")
    print("\n💡 El problema es con LangChain, no con la API de Gemini")
    
except Exception as e:
    error_str = str(e)
    print(f"❌ Error: {error_str}\n")
    
    if "429" in error_str or "quota" in error_str.lower():
        print("📊 PROBLEMA DE CUOTA DETECTADO\n")
        print("Posibles causas:")
        print("1. 🆓 API Key en tier gratuito restrictivo")
        print("2. 🕐 Límite por minuto (15 RPM) alcanzado")
        print("3. 📅 Límite diario alcanzado")
        print("4. 🌍 Restricción geográfica")
        print("\n💡 Soluciones recomendadas:")
        print("   a) Generar nueva API key en: https://makersuite.google.com/app/apikey")
        print("   b) Usar un proveedor alternativo (Groq, Ollama local)")
        print("   c) Simplificar el proyecto (menos requests)")
        
    elif "403" in error_str or "forbidden" in error_str.lower():
        print("🚫 PROBLEMA DE PERMISOS\n")
        print("Tu API key puede estar:")
        print("   - Restringida por región")
        print("   - Deshabilitada")
        print("   - Con restricciones de IP")
        
    elif "404" in error_str:
        print("❓ MODELO NO ENCONTRADO\n")
        print("El modelo 'gemini-flash-latest' no está disponible")

print("\n" + "="*80)

