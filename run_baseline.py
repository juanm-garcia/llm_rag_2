#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para ejecutar el baseline del sistema RAG.

Este script:
1. Carga documentos de Greenpeace
2. Crea el sistema RAG baseline
3. Genera dataset sintético (75+ preguntas)
4. Evalúa el baseline con las 4 métricas
5. Guarda resultados en results/
"""

import os
import json
from pathlib import Path
from datetime import datetime
from trabajo_final_rag import (
    RAGSystem,
    TestsetGenerator,
    RAGEvaluator,
    save_json,
    load_json
)

def main():
    print("\n" + "="*80)
    print("BASELINE - SISTEMA RAG CON GREENPEACE RESEARCH")
    print("="*80)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Crear carpeta de resultados
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    
    # =========================================================================
    # PASO 1: Cargar documentos
    # =========================================================================
    print("\n" + "="*80)
    print("PASO 1: CARGA DE DOCUMENTOS")
    print("="*80)
    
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
    
    # Cargar documentos
    raw_documents = rag_system.load_documents("greenpeace/docs")
    
    # Fragmentar con configuración baseline
    print("\n📝 Configuración Baseline:")
    print("   - Estrategia: recursive")
    print("   - Chunk size: 1000")
    print("   - Chunk overlap: 200")
    
    fragments = rag_system.split_documents(
        raw_documents,
        strategy="recursive",
        chunk_size=1000,
        chunk_overlap=200
    )
    
    # Indexar
    rag_system.index(fragments, reset=True)
    
    print(f"\n✅ Documentos listos:")
    print(f"   - Documentos originales: {len(raw_documents)}")
    print(f"   - Fragmentos indexados: {len(fragments)}")
    
    # =========================================================================
    # PASO 2: Generar dataset sintético
    # =========================================================================
    print("\n" + "="*80)
    print("PASO 2: GENERACIÓN DE DATASET SINTÉTICO")
    print("="*80)
    
    testset_path = results_dir / "testset.json"
    
    # Verificar si ya existe el testset
    if testset_path.exists():
        print(f"\n📂 Dataset sintético encontrado: {testset_path}")
        print("   ¿Deseas usar el existente o generar uno nuevo?")
        print("   (Usar existente ahorra tiempo)")
        
        # Para automatización, usar existente si está disponible
        testset = load_json(testset_path)
        print(f"   ✅ Usando testset existente con {len(testset)} preguntas")
    else:
        print("\n🧪 Generando nuevo dataset sintético...")
        # Usar mismo proveedor que el RAG system
        generator = TestsetGenerator(
            llm_model="llama-3.3-70b-versatile",
            llm_provider="groq"
        )
        
        # Usar una muestra de fragmentos para generar preguntas
        sample_size = min(200, len(fragments))
        print(f"   - Usando muestra de {sample_size} fragmentos")
        
        import random
        sample_fragments = random.sample(fragments, sample_size)
        
        testset = generator.generate_testset(
            documents=sample_fragments,
            num_questions=75,
            min_groundedness_score=4
        )
        
        # Guardar testset
        save_json(testset, testset_path)
        print(f"   ✅ Dataset guardado en: {testset_path}")
    
    # =========================================================================
    # PASO 3: Evaluar baseline
    # =========================================================================
    print("\n" + "="*80)
    print("PASO 3: EVALUACIÓN DEL BASELINE")
    print("="*80)
    
    # Usar mismo proveedor que el RAG system
    evaluator = RAGEvaluator(
        llm_model="llama-3.3-70b-versatile",
        llm_provider="groq"
    )
    
    baseline_results = evaluator.evaluate_testset(
        rag_system=rag_system,
        testset=testset,
        k=3,  # Baseline usa k=3
        experiment_name="baseline"
    )
    
    # Agregar configuración al resultado
    baseline_results["configuration"] = {
        "name": "baseline",
        "chunking_strategy": "recursive",
        "chunk_size": 1000,
        "chunk_overlap": 200,
        "k": 3,
        "llm_model": "llama-3.3-70b-versatile",
        "llm_provider": "groq",
        "embedding_model": "sentence-transformers/all-mpnet-base-v2"
    }
    baseline_results["timestamp"] = datetime.now().isoformat()
    
    # Guardar resultados
    baseline_path = results_dir / "baseline_results.json"
    save_json(baseline_results, baseline_path)
    
    # =========================================================================
    # RESUMEN FINAL
    # =========================================================================
    print("\n" + "="*80)
    print("RESUMEN BASELINE")
    print("="*80)
    
    metrics = baseline_results["aggregated_metrics"]
    
    print(f"\n📊 Métricas del Sistema Baseline:")
    print(f"   - Total preguntas evaluadas: {metrics['total_questions']}")
    print(f"   - Correctness:           {metrics['correctness']:.2f}%")
    print(f"   - Relevance:             {metrics['relevance']:.2f}%")
    print(f"   - Grounding:             {metrics['grounding']:.2f}%")
    print(f"   - Retrieval Relevance:   {metrics['retrieval_relevance']:.2f}%")
    
    print(f"\n💾 Archivos generados:")
    print(f"   - {testset_path}")
    print(f"   - {baseline_path}")
    
    print("\n✅ Baseline completado exitosamente!")
    print("\n💡 Siguiente paso: Ejecutar experimentos")
    print("   → python run_experiments.py")
    
    return baseline_results


if __name__ == "__main__":
    main()

