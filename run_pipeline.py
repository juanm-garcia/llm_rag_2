#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Pipeline completo del Trabajo Práctico Final - Sistema RAG.

Este script ejecuta todo el proceso de principio a fin:
1. Carga documentos de Greenpeace
2. Genera dataset sintético de 75+ preguntas
3. Evalúa sistema RAG baseline
4. Ejecuta todos los experimentos
5. Genera reporte comparativo final

IMPORTANTE: Este proceso puede tomar 2-4 horas dependiendo de:
- Tu conexión a internet (API calls a Gemini)
- Velocidad de tu CPU (embeddings locales)
- Cantidad de documentos procesados

El script guarda checkpoints, así que puedes interrumpirlo y continuará desde donde quedó.
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import time


def print_banner():
    """Imprime el banner inicial."""
    print("\n" + "="*80)
    print(" " * 15 + "TRABAJO PRÁCTICO FINAL")
    print(" " * 10 + "SISTEMA RAG CON GREENPEACE RESEARCH")
    print(" " * 20 + "ITBA - Data Science")
    print("="*80)
    print(f"\nFecha inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n⚠️  NOTA: Este proceso puede tomar 2-4 horas")
    print("   El progreso se guarda automáticamente y puedes interrumpir con Ctrl+C")


def check_environment():
    """Verifica que el entorno esté configurado correctamente."""
    print("\n" + "="*80)
    print("VERIFICANDO ENTORNO")
    print("="*80)
    
    # Verificar API key
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("\n❌ ERROR: GOOGLE_API_KEY no está configurada")
        print("\n📝 Para configurar tu API key:")
        print("   1. Obtén una API key gratuita en: https://makersuite.google.com/app/apikey")
        print("   2. Copia .env.example a .env")
        print("   3. Agrega tu API key en el archivo .env")
        print("   4. O exporta: export GOOGLE_API_KEY='tu-api-key'")
        return False
    
    print("✅ API Key configurada")
    
    # Verificar estructura de carpetas
    greenpeace_dir = Path("greenpeace/docs")
    if not greenpeace_dir.exists():
        print(f"\n❌ ERROR: No se encuentra la carpeta {greenpeace_dir}")
        return False
    
    pdf_count = len(list(greenpeace_dir.glob("*.pdf")))
    md_count = len(list(greenpeace_dir.glob("*.md")))
    
    print(f"✅ Carpeta de documentos encontrada")
    print(f"   - PDFs: {pdf_count}")
    print(f"   - Markdowns: {md_count}")
    
    # Verificar dependencias
    try:
        import langchain
        import langchain_google_genai
        import langchain_chroma
        import langchain_huggingface
        print("✅ Dependencias instaladas")
    except ImportError as e:
        print(f"\n❌ ERROR: Falta instalar dependencias")
        print(f"   {str(e)}")
        print("\n   Ejecuta: pip install -r requirements.txt")
        return False
    
    return True


def run_phase(phase_name: str, script_path: str):
    """
    Ejecuta una fase del pipeline.
    
    Args:
        phase_name: Nombre descriptivo de la fase
        script_path: Path al script a ejecutar
    """
    print("\n" + "="*80)
    print(f"FASE: {phase_name}")
    print("="*80)
    print(f"Ejecutando: {script_path}")
    print(f"Hora inicio: {datetime.now().strftime('%H:%M:%S')}\n")
    
    start_time = time.time()
    
    try:
        # Importar y ejecutar el módulo
        if script_path == "run_baseline.py":
            import run_baseline
            run_baseline.main()
        elif script_path == "run_experiments.py":
            import run_experiments
            run_experiments.main()
        
        elapsed = time.time() - start_time
        print(f"\n✅ Fase completada en {elapsed/60:.1f} minutos")
        return True
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrumpido por el usuario")
        print("   El progreso se ha guardado. Puedes continuar ejecutando:")
        print(f"   → python {script_path}")
        return False
    
    except Exception as e:
        print(f"\n❌ ERROR en fase {phase_name}:")
        print(f"   {str(e)}")
        print("\n   Para debug, ejecuta directamente:")
        print(f"   → python {script_path}")
        return False


def print_summary():
    """Imprime un resumen final de los resultados."""
    print("\n" + "="*80)
    print("RESUMEN FINAL DEL PIPELINE")
    print("="*80)
    
    results_dir = Path("results")
    
    # Listar archivos generados
    if results_dir.exists():
        files = list(results_dir.glob("*.json")) + list(results_dir.glob("*.csv"))
        
        print(f"\n📁 Archivos generados ({len(files)}):")
        for f in sorted(files):
            size_kb = f.stat().st_size / 1024
            print(f"   - {f.name} ({size_kb:.1f} KB)")
        
        # Cargar y mostrar comparativa si existe
        comparison_path = results_dir / "comparison.csv"
        if comparison_path.exists():
            import pandas as pd
            df = pd.read_csv(comparison_path)
            
            print(f"\n📊 Resultados de los experimentos:")
            print(f"   Total experimentos: {len(df)}")
            
            print(f"\n   🏆 Top 3 por Correctness:")
            top3 = df.nlargest(3, "correctness")
            for i, row in enumerate(top3.itertuples(), 1):
                print(f"      {i}. {row.experiment}: {row.correctness:.2f}%")
            
            print(f"\n   📈 Estadísticas generales:")
            print(f"      - Correctness promedio: {df['correctness'].mean():.2f}%")
            print(f"      - Relevance promedio: {df['relevance'].mean():.2f}%")
            print(f"      - Grounding promedio: {df['grounding'].mean():.2f}%")
            print(f"      - Retrieval Relevance promedio: {df['retrieval_relevance'].mean():.2f}%")
    
    print(f"\n💾 Todos los resultados están en: {results_dir}/")
    print("\n📖 Para más detalles, revisa:")
    print("   - JOURNAL.md: Documentación del proceso")
    print("   - results/comparison.csv: Tabla comparativa de experimentos")
    print("   - results/experiment_*.json: Resultados detallados por experimento")


def main():
    """Ejecuta el pipeline completo."""
    print_banner()
    
    # Verificar entorno
    if not check_environment():
        print("\n❌ El pipeline no puede continuar debido a errores de configuración.")
        sys.exit(1)
    
    print("\n✅ Entorno verificado correctamente")
    print("\n🚀 Iniciando pipeline completo...")
    
    # Crear carpeta de resultados
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    
    pipeline_start_time = time.time()
    
    # ==========================================================================
    # FASE 1: BASELINE
    # ==========================================================================
    success = run_phase(
        phase_name="1 - BASELINE (Carga, Dataset, Evaluación inicial)",
        script_path="run_baseline.py"
    )
    
    if not success:
        print("\n⚠️  Pipeline detenido en Fase 1")
        print("   Para continuar, ejecuta: python run_baseline.py")
        return
    
    # ==========================================================================
    # FASE 2: EXPERIMENTOS
    # ==========================================================================
    print("\n" + "="*80)
    print("TRANSICIÓN A FASE 2")
    print("="*80)
    print("\n⏸️  El baseline está completo.")
    print("   La siguiente fase ejecutará todos los experimentos (~1-2 horas)")
    print("\n   Puedes:")
    print("   - Presionar Enter para continuar")
    print("   - Ctrl+C para detener y revisar resultados baseline")
    
    try:
        input("\nPresiona Enter para continuar...")
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline detenido por el usuario")
        print("   Para continuar con los experimentos:")
        print("   → python run_experiments.py")
        return
    
    success = run_phase(
        phase_name="2 - EXPERIMENTOS (25 configuraciones diferentes)",
        script_path="run_experiments.py"
    )
    
    if not success:
        print("\n⚠️  Pipeline detenido en Fase 2")
        print("   Para continuar, ejecuta: python run_experiments.py")
        return
    
    # ==========================================================================
    # FINALIZACIÓN
    # ==========================================================================
    total_elapsed = time.time() - pipeline_start_time
    
    print("\n" + "="*80)
    print("✅ PIPELINE COMPLETADO EXITOSAMENTE")
    print("="*80)
    print(f"\nTiempo total: {total_elapsed/60:.1f} minutos ({total_elapsed/3600:.1f} horas)")
    
    print_summary()
    
    print("\n" + "="*80)
    print("🎉 ¡TRABAJO PRÁCTICO COMPLETADO!")
    print("="*80)
    print("\n📝 Próximos pasos:")
    print("   1. Revisar results/comparison.csv para análisis comparativo")
    print("   2. Revisar JOURNAL.md para documentación")
    print("   3. Analizar experimentos individuales en results/experiment_*.json")
    print("   4. Considerar ejecutar experimentos adicionales si lo deseas")
    
    print(f"\n✨ Fecha finalización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrumpido por el usuario")
        print("   El progreso ha sido guardado.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ ERROR FATAL: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

