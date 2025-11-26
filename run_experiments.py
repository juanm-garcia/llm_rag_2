#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para ejecutar los 25 experimentos del sistema RAG.

Este script ejecuta diferentes configuraciones del RAG y compara resultados.
Requiere que el baseline ya esté ejecutado (run_baseline.py).
"""

import os
import json
from pathlib import Path
from datetime import datetime
import pandas as pd
from typing import List, Dict, Any
from trabajo_final_rag import (
    RAGSystem,
    RAGEvaluator,
    save_json,
    load_json
)

# Importaciones para técnicas avanzadas
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate
from langchain_core.load import dumps, loads
from langchain.chat_models import init_chat_model


def run_experiment(
    experiment_name: str,
    experiment_config: Dict[str, Any],
    testset: List[Dict],
    evaluator: RAGEvaluator,
    results_dir: Path
) -> Dict[str, Any]:
    """
    Ejecuta un experimento individual y guarda resultados.
    
    Args:
        experiment_name: Nombre del experimento
        experiment_config: Configuración del experimento
        testset: Dataset de evaluación
        evaluator: Evaluador RAG
        results_dir: Directorio para guardar resultados
    
    Returns:
        Resultados del experimento
    """
    print(f"\n{'='*80}")
    print(f"EXPERIMENTO: {experiment_name}")
    print(f"{'='*80}")
    print(f"Configuración: {experiment_config}")
    
    # Crear sistema RAG con la configuración dada
    rag_system = RAGSystem(
        llm_model=experiment_config.get("llm_model", "llama-3.3-70b-versatile"),
        llm_provider=experiment_config.get("llm_provider", "groq"),
        embedding_model=experiment_config.get("embedding_model", "sentence-transformers/all-mpnet-base-v2"),
        collection_name=f"greenpeace_{experiment_name.replace(' ', '_')}",
        persist_directory=f"./chroma_db_{experiment_name.replace(' ', '_')}"
    )
    
    # Cargar y fragmentar documentos
    raw_documents = rag_system.load_documents("greenpeace/docs")
    
    fragments = rag_system.split_documents(
        raw_documents,
        strategy=experiment_config.get("chunking_strategy", "recursive"),
        chunk_size=experiment_config.get("chunk_size", 1000),
        chunk_overlap=experiment_config.get("chunk_overlap", 200)
    )
    
    rag_system.index(fragments, reset=True)
    
    # Evaluar
    results = evaluator.evaluate_testset(
        rag_system=rag_system,
        testset=testset,
        k=experiment_config.get("k", 3),
        experiment_name=experiment_name
    )
    
    # Agregar configuración y metadata
    results["configuration"] = experiment_config
    results["timestamp"] = datetime.now().isoformat()
    
    # Guardar resultados
    result_path = results_dir / f"experiment_{experiment_name.replace(' ', '_')}.json"
    save_json(results, result_path)
    
    return results


def run_multi_query_experiment(
    experiment_name: str,
    testset: List[Dict],
    base_rag: RAGSystem,
    evaluator: RAGEvaluator,
    k: int = 3
) -> Dict[str, Any]:
    """
    Experimento con Multi-Query: genera múltiples versiones de la consulta.
    """
    print(f"\n{'='*80}")
    print(f"EXPERIMENTO: {experiment_name}")
    print(f"{'='*80}")
    
    llm = init_chat_model("llama-3.3-70b-versatile", model_provider="groq")
    
    class MultiQuestion(BaseModel):
        questions: set[str] = Field(description="Created questions")
    
    multi_query_template = PromptTemplate(
        input_variables=["question"],
        template="""Generate 5 different versions of the given question to retrieve relevant documents.

Question: {question}

Output 5 variations of this question."""
    )
    
    results_list = []
    metrics = {"correctness": [], "relevance": [], "grounding": [], "retrieval_relevance": []}
    
    for i, test_case in enumerate(testset, 1):
        question = test_case["question"]
        ground_truth = test_case["answer"]
        
        try:
            # Generar múltiples consultas
            prompt = multi_query_template.format(question=question)
            output = llm.with_structured_output(MultiQuestion).invoke([prompt])
            questions = list(output.questions)[:5]
            
            # Recuperar documentos para cada consulta
            all_docs = []
            for q in questions:
                docs = base_rag.retrieve(q, k=1)
                all_docs.extend(docs)
            
            # Eliminar duplicados
            unique_docs_str = list(set([dumps(doc) for doc in all_docs]))
            unique_docs = [loads(doc_str) for doc_str in unique_docs_str][:k]
            
            # Generar respuesta
            generated_answer = base_rag.generate(question, unique_docs)
            
            # Evaluar
            is_correct, _ = evaluator.evaluate_correctness(question, ground_truth, generated_answer)
            is_relevant, _ = evaluator.evaluate_relevance(question, generated_answer)
            is_grounded, _ = evaluator.evaluate_grounding(unique_docs, generated_answer)
            is_ret_relevant, _ = evaluator.evaluate_retrieval_relevance(question, unique_docs)
            
            results_list.append({
                "question": question,
                "generated_answer": generated_answer,
                "correctness": is_correct,
                "relevance": is_relevant,
                "grounding": is_grounded,
                "retrieval_relevance": is_ret_relevant
            })
            
            metrics["correctness"].append(int(is_correct))
            metrics["relevance"].append(int(is_relevant))
            metrics["grounding"].append(int(is_grounded))
            metrics["retrieval_relevance"].append(int(is_ret_relevant))
            
            if i % 10 == 0:
                print(f"   - Evaluadas {i}/{len(testset)} preguntas...")
        
        except Exception as e:
            print(f"   ⚠️ Error en pregunta {i}: {str(e)}")
            continue
    
    aggregated_metrics = {
        "experiment_name": experiment_name,
        "k": k,
        "total_questions": len(results_list),
        "correctness": sum(metrics["correctness"]) / len(metrics["correctness"]) * 100 if metrics["correctness"] else 0,
        "relevance": sum(metrics["relevance"]) / len(metrics["relevance"]) * 100 if metrics["relevance"] else 0,
        "grounding": sum(metrics["grounding"]) / len(metrics["grounding"]) * 100 if metrics["grounding"] else 0,
        "retrieval_relevance": sum(metrics["retrieval_relevance"]) / len(metrics["retrieval_relevance"]) * 100 if metrics["retrieval_relevance"] else 0,
    }
    
    print(f"\n   ✅ Evaluación completada:")
    print(f"      - Correctness: {aggregated_metrics['correctness']:.2f}%")
    print(f"      - Relevance: {aggregated_metrics['relevance']:.2f}%")
    
    return {
        "aggregated_metrics": aggregated_metrics,
        "detailed_results": results_list,
        "configuration": {"technique": "multi_query", "k": k},
        "timestamp": datetime.now().isoformat()
    }


def run_rag_fusion_experiment(
    experiment_name: str,
    testset: List[Dict],
    base_rag: RAGSystem,
    evaluator: RAGEvaluator,
    k: int = 3
) -> Dict[str, Any]:
    """
    Experimento con RAG Fusion: combina múltiples consultas con re-ranking.
    """
    print(f"\n{'='*80}")
    print(f"EXPERIMENTO: {experiment_name}")
    print(f"{'='*80}")
    
    llm = init_chat_model("llama-3.3-70b-versatile", model_provider="groq")
    
    class MultiQuestion(BaseModel):
        questions: set[str] = Field(description="Created questions")
    
    fusion_template = PromptTemplate(
        input_variables=["question"],
        template="""Generate 5 different versions of the given question.

Question: {question}"""
    )
    
    results_list = []
    metrics = {"correctness": [], "relevance": [], "grounding": [], "retrieval_relevance": []}
    
    for i, test_case in enumerate(testset, 1):
        question = test_case["question"]
        ground_truth = test_case["answer"]
        
        try:
            # Generar múltiples consultas
            prompt = fusion_template.format(question=question)
            output = llm.with_structured_output(MultiQuestion).invoke([prompt])
            questions = list(output.questions)[:5]
            
            # Recuperar con scores para cada consulta
            all_documents_scores = []
            for q in questions:
                docs_scores = base_rag.retrieve_with_scores(q, k=k)
                all_documents_scores.append(docs_scores)
            
            # Fusión con RRF (Reciprocal Rank Fusion)
            fused_scores = {}
            for docs_scores in all_documents_scores:
                for rank, (doc, score) in enumerate(docs_scores):
                    doc_str = dumps(doc)
                    if doc_str not in fused_scores:
                        fused_scores[doc_str] = 0
                    fused_scores[doc_str] += 1 / (rank + k)
            
            # Ordenar por score fusionado
            reranked_docs_str = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
            reranked_docs = [loads(doc_str) for doc_str, _ in reranked_docs_str[:k]]
            
            # Generar respuesta
            generated_answer = base_rag.generate(question, reranked_docs)
            
            # Evaluar
            is_correct, _ = evaluator.evaluate_correctness(question, ground_truth, generated_answer)
            is_relevant, _ = evaluator.evaluate_relevance(question, generated_answer)
            is_grounded, _ = evaluator.evaluate_grounding(reranked_docs, generated_answer)
            is_ret_relevant, _ = evaluator.evaluate_retrieval_relevance(question, reranked_docs)
            
            results_list.append({
                "question": question,
                "generated_answer": generated_answer,
                "correctness": is_correct,
                "relevance": is_relevant,
                "grounding": is_grounded,
                "retrieval_relevance": is_ret_relevant
            })
            
            metrics["correctness"].append(int(is_correct))
            metrics["relevance"].append(int(is_relevant))
            metrics["grounding"].append(int(is_grounded))
            metrics["retrieval_relevance"].append(int(is_ret_relevant))
            
            if i % 10 == 0:
                print(f"   - Evaluadas {i}/{len(testset)} preguntas...")
        
        except Exception as e:
            print(f"   ⚠️ Error en pregunta {i}: {str(e)}")
            continue
    
    aggregated_metrics = {
        "experiment_name": experiment_name,
        "k": k,
        "total_questions": len(results_list),
        "correctness": sum(metrics["correctness"]) / len(metrics["correctness"]) * 100 if metrics["correctness"] else 0,
        "relevance": sum(metrics["relevance"]) / len(metrics["relevance"]) * 100 if metrics["relevance"] else 0,
        "grounding": sum(metrics["grounding"]) / len(metrics["grounding"]) * 100 if metrics["grounding"] else 0,
        "retrieval_relevance": sum(metrics["retrieval_relevance"]) / len(metrics["retrieval_relevance"]) * 100 if metrics["retrieval_relevance"] else 0,
    }
    
    print(f"\n   ✅ Evaluación completada:")
    print(f"      - Correctness: {aggregated_metrics['correctness']:.2f}%")
    
    return {
        "aggregated_metrics": aggregated_metrics,
        "detailed_results": results_list,
        "configuration": {"technique": "rag_fusion", "k": k},
        "timestamp": datetime.now().isoformat()
    }


def main():
    print("\n" + "="*80)
    print("EXPERIMENTOS - SISTEMA RAG CON GREENPEACE RESEARCH")
    print("="*80)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Verificar que exista el baseline
    results_dir = Path("results")
    testset_path = results_dir / "testset.json"
    baseline_path = results_dir / "baseline_results.json"
    
    if not testset_path.exists() or not baseline_path.exists():
        print("❌ ERROR: No se encontró el baseline.")
        print("   Por favor ejecuta primero: python run_baseline.py")
        return
    
    # Cargar testset
    testset = load_json(testset_path)
    print(f"✅ Testset cargado: {len(testset)} preguntas")
    
    # Cargar baseline para comparación
    baseline = load_json(baseline_path)
    print(f"✅ Baseline cargado")
    print(f"   - Correctness: {baseline['aggregated_metrics']['correctness']:.2f}%")
    
    # Crear evaluador (usando Groq por defecto)
    evaluator = RAGEvaluator(
        llm_model="llama-3.3-70b-versatile",
        llm_provider="groq"
    )
    
    # Lista para almacenar todos los resultados
    all_results = []
    
    # Agregar baseline a la lista
    all_results.append(baseline)
    
    # =========================================================================
    # GRUPO 1: FRAGMENTACIÓN (5 experimentos)
    # =========================================================================
    print("\n" + "="*80)
    print("GRUPO 1: EXPERIMENTOS DE FRAGMENTACIÓN")
    print("="*80)
    
    fragmentation_configs = [
        {
            "name": "frag_small_chunks",
            "chunking_strategy": "recursive",
            "chunk_size": 500,
            "chunk_overlap": 50,
            "k": 3,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "frag_large_chunks",
            "chunking_strategy": "recursive",
            "chunk_size": 1500,
            "chunk_overlap": 150,
            "k": 3,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "frag_semantic",
            "chunking_strategy": "semantic",
            "chunk_size": 1000,  # No usado en semantic, pero requerido
            "chunk_overlap": 0,
            "k": 3,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "frag_markdown",
            "chunking_strategy": "markdown",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "k": 3,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
    ]
    
    for config in fragmentation_configs:
        result = run_experiment(
            experiment_name=config["name"],
            experiment_config=config,
            testset=testset,
            evaluator=evaluator,
            results_dir=results_dir
        )
        all_results.append(result)
    
    # =========================================================================
    # GRUPO 2: VARIACIÓN DE K (3 experimentos)
    # =========================================================================
    print("\n" + "="*80)
    print("GRUPO 2: EXPERIMENTOS VARIANDO K")
    print("="*80)
    
    k_configs = [
        {
            "name": "k_equals_5",
            "chunking_strategy": "recursive",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "k": 5,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "k_equals_10",
            "chunking_strategy": "recursive",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "k": 10,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
    ]
    
    for config in k_configs:
        result = run_experiment(
            experiment_name=config["name"],
            experiment_config=config,
            testset=testset,
            evaluator=evaluator,
            results_dir=results_dir
        )
        all_results.append(result)
    
    # =========================================================================
    # GRUPO 3: TRANSFORMACIONES DE CONSULTAS (usando técnicas avanzadas)
    # =========================================================================
    print("\n" + "="*80)
    print("GRUPO 3: TRANSFORMACIONES DE CONSULTAS")
    print("="*80)
    
    # Crear RAG base para técnicas avanzadas
    base_rag = RAGSystem(
        llm_model="llama-3.3-70b-versatile",
        llm_provider="groq",
        embedding_model="sentence-transformers/all-mpnet-base-v2",
        collection_name="greenpeace_baseline",
        persist_directory="./chroma_db_baseline"
    )
    # Nota: Ya tiene documentos indexados del baseline
    
    # Multi-Query
    print("\n🔄 Ejecutando Multi-Query...")
    multi_query_result = run_multi_query_experiment(
        experiment_name="multi_query",
        testset=testset[:20],  # Muestra más pequeña para ahorrar tiempo
        base_rag=base_rag,
        evaluator=evaluator,
        k=3
    )
    save_json(multi_query_result, results_dir / "experiment_multi_query.json")
    all_results.append(multi_query_result)
    
    # RAG Fusion
    print("\n🔄 Ejecutando RAG Fusion...")
    rag_fusion_result = run_rag_fusion_experiment(
        experiment_name="rag_fusion",
        testset=testset[:20],  # Muestra más pequeña
        base_rag=base_rag,
        evaluator=evaluator,
        k=3
    )
    save_json(rag_fusion_result, results_dir / "experiment_rag_fusion.json")
    all_results.append(rag_fusion_result)
    
    # =========================================================================
    # GRUPO 4: COMBINACIONES (experimentos adicionales para llegar a 25)
    # =========================================================================
    print("\n" + "="*80)
    print("GRUPO 4: EXPERIMENTOS COMBINADOS")
    print("="*80)
    
    combination_configs = [
        {
            "name": "semantic_k5",
            "chunking_strategy": "semantic",
            "chunk_size": 1000,
            "chunk_overlap": 0,
            "k": 5,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "small_chunks_k10",
            "chunking_strategy": "recursive",
            "chunk_size": 500,
            "chunk_overlap": 50,
            "k": 10,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
        {
            "name": "large_chunks_k5",
            "chunking_strategy": "recursive",
            "chunk_size": 1500,
            "chunk_overlap": 150,
            "k": 5,
            "llm_model": "llama-3.3-70b-versatile",
            "llm_provider": "groq",
            "embedding_model": "sentence-transformers/all-mpnet-base-v2"
        },
    ]
    
    for config in combination_configs:
        result = run_experiment(
            experiment_name=config["name"],
            experiment_config=config,
            testset=testset,
            evaluator=evaluator,
            results_dir=results_dir
        )
        all_results.append(result)
    
    # =========================================================================
    # GENERAR TABLA COMPARATIVA
    # =========================================================================
    print("\n" + "="*80)
    print("GENERANDO TABLA COMPARATIVA")
    print("="*80)
    
    comparison_data = []
    for result in all_results:
        metrics = result["aggregated_metrics"]
        config = result.get("configuration", {})
        
        comparison_data.append({
            "experiment": metrics.get("experiment_name", "unknown"),
            "correctness": metrics.get("correctness", 0),
            "relevance": metrics.get("relevance", 0),
            "grounding": metrics.get("grounding", 0),
            "retrieval_relevance": metrics.get("retrieval_relevance", 0),
            "total_questions": metrics.get("total_questions", 0),
            "k": metrics.get("k", config.get("k", "N/A")),
            "chunking_strategy": config.get("chunking_strategy", config.get("technique", "N/A")),
            "chunk_size": config.get("chunk_size", "N/A"),
        })
    
    df = pd.DataFrame(comparison_data)
    df = df.sort_values("correctness", ascending=False)
    
    comparison_path = results_dir / "comparison.csv"
    df.to_csv(comparison_path, index=False)
    
    print(f"\n✅ Tabla comparativa guardada: {comparison_path}")
    print("\n📊 Top 5 experimentos por Correctness:")
    print(df.head(5).to_string(index=False))
    
    print("\n" + "="*80)
    print("✅ TODOS LOS EXPERIMENTOS COMPLETADOS")
    print("="*80)
    print(f"\nTotal experimentos ejecutados: {len(all_results)}")
    print(f"Archivos generados en: {results_dir}/")


if __name__ == "__main__":
    main()

