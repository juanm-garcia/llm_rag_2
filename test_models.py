#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para probar qué modelos Gemini están disponibles.
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("\n" + "="*80)
print("PROBANDO MODELOS GEMINI DISPONIBLES")
print("="*80)

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ GOOGLE_API_KEY no encontrada")
    exit(1)

print(f"\n✅ API Key: {api_key[:4]}...{api_key[-4:]}")

# Probar con google-generativeai directamente
print("\n1️⃣ Listando modelos disponibles con google-generativeai...")

try:
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    
    print("\nModelos disponibles:")
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"   ✅ {model.name}")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Probar modelos específicos con langchain
print("\n2️⃣ Probando modelos específicos con langchain...")

from langchain.chat_models import init_chat_model

models_to_test = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest", 
    "gemini-1.5-pro",
    "gemini-1.5-pro-latest",
    "gemini-pro",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-pro",
]

for model_name in models_to_test:
    try:
        print(f"\n   Probando: {model_name}")
        model = init_chat_model(model_name, model_provider="google_genai")
        response = model.invoke([{"role": "user", "content": "Hi"}])
        print(f"   ✅ FUNCIONA: {model_name}")
        print(f"      Respuesta: {response.content[:50]}...")
        break  # Si uno funciona, usar ese
    except Exception as e:
        error_msg = str(e)[:100]
        print(f"   ❌ Error: {error_msg}...")

print("\n" + "="*80)

