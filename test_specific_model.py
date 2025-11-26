#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test específico del modelo gemini-flash-latest"""

import os
from dotenv import load_dotenv
load_dotenv()

from langchain.chat_models import init_chat_model

print("\n🧪 Probando: gemini-flash-latest")
print("="*60)

try:
    model = init_chat_model("gemini-flash-latest", model_provider="google_genai")
    response = model.invoke([{"role": "user", "content": "Say OK"}])
    print(f"✅ FUNCIONA!")
    print(f"Respuesta: {response.content}")
except Exception as e:
    print(f"❌ Error: {e}")

