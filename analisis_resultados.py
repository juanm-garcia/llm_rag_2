#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de Análisis de Resultados - Trabajo Práctico Final RAG

Este script carga y analiza los resultados de todos los experimentos,
generando visualizaciones y estadísticas comparativas.

Ejecutar después de run_pipeline.py o run_experiments.py
"""

import pandas as pd
import json
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any

# Configurar estilo de gráficos
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


def load_results(results_dir: str = "results") -> Dict[str, Any]:
    """
    Carga todos los resultados de experimentos.
    
    Returns:
        Diccionario con todos los datos cargados
    """
    results_path = Path(results_dir)
    
    if not results_path.exists():
        print(f"❌ No se encuentra la carpeta {results_dir}")
        print("   Por favor ejecuta primero: python run_pipeline.py")
        return {}
    
    print(f"\n📂 Cargando resultados desde {results_dir}/...")
    
    data = {}
    
    # Cargar testset
    testset_path = results_path / "testset.json"
    if testset_path.exists():
        with open(testset_path, 'r', encoding='utf-8') as f:
            data['testset'] = json.load(f)
        print(f"   ✅ Testset: {len(data['testset'])} preguntas")
    
    # Cargar baseline
    baseline_path = results_path / "baseline_results.json"
    if baseline_path.exists():
        with open(baseline_path, 'r', encoding='utf-8') as f:
            data['baseline'] = json.load(f)
        print(f"   ✅ Baseline cargado")
    
    # Cargar todos los experimentos
    experiment_files = list(results_path.glob("experiment_*.json"))
    data['experiments'] = []
    for exp_file in experiment_files:
        with open(exp_file, 'r', encoding='utf-8') as f:
            exp_data = json.load(f)
            data['experiments'].append(exp_data)
    
    print(f"   ✅ {len(data['experiments'])} experimentos cargados")
    
    # Cargar tabla comparativa
    comparison_path = results_path / "comparison.csv"
    if comparison_path.exists():
        data['comparison'] = pd.read_csv(comparison_path)
        print(f"   ✅ Tabla comparativa cargada")
    
    return data


def print_summary_statistics(data: Dict[str, Any]):
    """Imprime estadísticas resumidas de los resultados."""
    print("\n" + "="*80)
    print("ESTADÍSTICAS RESUMIDAS")
    print("="*80)
    
    if 'comparison' not in data:
        print("❌ No hay datos de comparación disponibles")
        return
    
    df = data['comparison']
    
    print(f"\n📊 Total de experimentos: {len(df)}")
    
    print("\n📈 Estadísticas por métrica:")
    metrics = ['correctness', 'relevance', 'grounding', 'retrieval_relevance']
    
    stats_data = []
    for metric in metrics:
        if metric in df.columns:
            stats_data.append({
                'Métrica': metric.replace('_', ' ').title(),
                'Promedio': f"{df[metric].mean():.2f}%",
                'Mínimo': f"{df[metric].min():.2f}%",
                'Máximo': f"{df[metric].max():.2f}%",
                'Desv. Std': f"{df[metric].std():.2f}%"
            })
    
    stats_df = pd.DataFrame(stats_data)
    print(stats_df.to_string(index=False))
    
    print("\n🏆 Top 5 Experimentos por Correctness:")
    top5 = df.nlargest(5, 'correctness')[['experiment', 'correctness', 'relevance', 'grounding']]
    print(top5.to_string(index=False))
    
    print("\n📉 Bottom 3 Experimentos por Correctness:")
    bottom3 = df.nsmallest(3, 'correctness')[['experiment', 'correctness', 'relevance', 'grounding']]
    print(bottom3.to_string(index=False))


def plot_metrics_comparison(data: Dict[str, Any], save: bool = True):
    """
    Genera gráfico comparativo de todas las métricas.
    
    Args:
        data: Datos cargados
        save: Si True, guarda el gráfico en results/
    """
    if 'comparison' not in data:
        print("❌ No hay datos de comparación disponibles")
        return
    
    df = data['comparison']
    
    # Preparar datos
    metrics = ['correctness', 'relevance', 'grounding', 'retrieval_relevance']
    metric_names = ['Correctness', 'Relevance', 'Grounding', 'Retrieval Relevance']
    
    # Crear gráfico de barras
    fig, ax = plt.subplots(figsize=(14, 8))
    
    x = range(len(df))
    width = 0.2
    
    for i, (metric, name) in enumerate(zip(metrics, metric_names)):
        if metric in df.columns:
            ax.bar([xi + i*width for xi in x], df[metric], width, label=name, alpha=0.8)
    
    ax.set_xlabel('Experimentos', fontsize=12)
    ax.set_ylabel('Porcentaje (%)', fontsize=12)
    ax.set_title('Comparación de Métricas por Experimento', fontsize=14, fontweight='bold')
    ax.set_xticks([xi + width*1.5 for xi in x])
    ax.set_xticklabels(df['experiment'], rotation=45, ha='right')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    if save:
        output_path = Path("results") / "metrics_comparison.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"\n💾 Gráfico guardado: {output_path}")
    
    plt.show()


def plot_metric_heatmap(data: Dict[str, Any], save: bool = True):
    """
    Genera heatmap de correlación entre métricas.
    
    Args:
        data: Datos cargados
        save: Si True, guarda el gráfico
    """
    if 'comparison' not in data:
        print("❌ No hay datos de comparación disponibles")
        return
    
    df = data['comparison']
    metrics = ['correctness', 'relevance', 'grounding', 'retrieval_relevance']
    
    # Filtrar solo las métricas que existen
    available_metrics = [m for m in metrics if m in df.columns]
    
    if len(available_metrics) < 2:
        print("❌ No hay suficientes métricas para correlación")
        return
    
    # Calcular correlación
    corr = df[available_metrics].corr()
    
    # Crear heatmap
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        corr,
        annot=True,
        fmt='.2f',
        cmap='coolwarm',
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8}
    )
    
    ax.set_title('Correlación entre Métricas', fontsize=14, fontweight='bold')
    
    # Renombrar ejes
    labels = [m.replace('_', ' ').title() for m in available_metrics]
    ax.set_xticklabels(labels, rotation=45, ha='right')
    ax.set_yticklabels(labels, rotation=0)
    
    plt.tight_layout()
    
    if save:
        output_path = Path("results") / "correlation_heatmap.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"💾 Heatmap guardado: {output_path}")
    
    plt.show()


def plot_k_comparison(data: Dict[str, Any], save: bool = True):
    """
    Compara el impacto de diferentes valores de k.
    
    Args:
        data: Datos cargados
        save: Si True, guarda el gráfico
    """
    if 'comparison' not in data:
        print("❌ No hay datos de comparación disponibles")
        return
    
    df = data['comparison']
    
    # Filtrar experimentos con diferentes k
    if 'k' not in df.columns:
        print("❌ No hay información de k en los datos")
        return
    
    # Agrupar por k y calcular promedio
    k_df = df.groupby('k')[['correctness', 'relevance', 'grounding', 'retrieval_relevance']].mean()
    
    # Crear gráfico
    fig, ax = plt.subplots(figsize=(10, 6))
    
    k_df.plot(kind='bar', ax=ax, alpha=0.8)
    
    ax.set_xlabel('Valor de k (documentos recuperados)', fontsize=12)
    ax.set_ylabel('Porcentaje (%)', fontsize=12)
    ax.set_title('Impacto del valor de k en las métricas', fontsize=14, fontweight='bold')
    ax.legend(['Correctness', 'Relevance', 'Grounding', 'Retrieval Relevance'])
    ax.grid(axis='y', alpha=0.3)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    
    plt.tight_layout()
    
    if save:
        output_path = Path("results") / "k_comparison.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"💾 Gráfico guardado: {output_path}")
    
    plt.show()


def generate_markdown_report(data: Dict[str, Any], output_path: str = "results/INFORME_RESULTADOS.md"):
    """
    Genera un informe en Markdown con todos los resultados.
    
    Args:
        data: Datos cargados
        output_path: Ruta donde guardar el informe
    """
    print(f"\n📝 Generando informe en Markdown...")
    
    report = []
    report.append("# Informe de Resultados - Sistema RAG Greenpeace\n")
    report.append(f"**Fecha:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    report.append("---\n")
    
    # Resumen ejecutivo
    report.append("## 📊 Resumen Ejecutivo\n")
    
    if 'testset' in data:
        report.append(f"- **Total preguntas evaluadas:** {len(data['testset'])}")
    
    if 'comparison' in data:
        df = data['comparison']
        report.append(f"- **Total experimentos ejecutados:** {len(df)}")
        
        best_exp = df.loc[df['correctness'].idxmax()]
        report.append(f"\n### 🏆 Mejor Experimento\n")
        report.append(f"- **Nombre:** {best_exp['experiment']}")
        report.append(f"- **Correctness:** {best_exp['correctness']:.2f}%")
        report.append(f"- **Relevance:** {best_exp['relevance']:.2f}%")
        report.append(f"- **Grounding:** {best_exp['grounding']:.2f}%")
        report.append(f"- **Retrieval Relevance:** {best_exp['retrieval_relevance']:.2f}%\n")
        
        # Tabla de experimentos
        report.append("## 📋 Tabla Comparativa de Experimentos\n")
        report.append(df.to_markdown(index=False))
        report.append("\n")
        
        # Estadísticas
        report.append("## 📈 Estadísticas Generales\n")
        report.append("| Métrica | Promedio | Mínimo | Máximo | Desv. Std |")
        report.append("|---------|----------|---------|---------|-----------|")
        
        for metric in ['correctness', 'relevance', 'grounding', 'retrieval_relevance']:
            if metric in df.columns:
                report.append(
                    f"| {metric.title()} | "
                    f"{df[metric].mean():.2f}% | "
                    f"{df[metric].min():.2f}% | "
                    f"{df[metric].max():.2f}% | "
                    f"{df[metric].std():.2f}% |"
                )
        
        report.append("\n")
    
    # Guardar informe
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    print(f"✅ Informe guardado: {output_path}")


def main():
    """Función principal de análisis."""
    print("\n" + "="*80)
    print("ANÁLISIS DE RESULTADOS - TRABAJO PRÁCTICO FINAL RAG")
    print("="*80)
    
    # Cargar datos
    data = load_results()
    
    if not data:
        print("\n❌ No se pudieron cargar los resultados")
        print("   Asegúrate de haber ejecutado: python run_pipeline.py")
        return
    
    # Estadísticas resumidas
    print_summary_statistics(data)
    
    # Generar visualizaciones
    print("\n" + "="*80)
    print("GENERANDO VISUALIZACIONES")
    print("="*80)
    
    try:
        plot_metrics_comparison(data, save=True)
        plot_metric_heatmap(data, save=True)
        plot_k_comparison(data, save=True)
    except Exception as e:
        print(f"⚠️  Error generando gráficos: {str(e)}")
        print("   Continuando con el informe...")
    
    # Generar informe Markdown
    try:
        generate_markdown_report(data)
    except Exception as e:
        print(f"⚠️  Error generando informe: {str(e)}")
    
    print("\n" + "="*80)
    print("✅ ANÁLISIS COMPLETADO")
    print("="*80)
    print("\n📁 Archivos generados:")
    print("   - results/metrics_comparison.png")
    print("   - results/correlation_heatmap.png")
    print("   - results/k_comparison.png")
    print("   - results/INFORME_RESULTADOS.md")


if __name__ == "__main__":
    main()

