# -*- coding: utf-8 -*-
"""
Trabajo Práctico Final - Sistema RAG con Greenpeace Research
Maestría en Data Science - ITBA

Este archivo integra todas las funcionalidades para:
1. Cargar documentos de Greenpeace
2. Crear sistema RAG con diferentes configuraciones
3. Generar dataset sintético de evaluación
4. Evaluar métricas en baseline y experimentos
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from datetime import datetime
import pandas as pd

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Langchain imports
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
    MarkdownHeaderTextSplitter
)
from langchain_experimental.text_splitter import SemanticChunker
from langchain_core.load import dumps, loads

# Pydantic for structured outputs
from pydantic import BaseModel, Field

print("=" * 80)
print("TRABAJO PRÁCTICO FINAL - SISTEMA RAG CON GREENPEACE RESEARCH")
print("=" * 80)

# Verify API key is loaded
# Verificar API Keys disponibles
groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GOOGLE_API_KEY")

print("\n🔑 Estado de API Keys:")
if groq_key:
    print(f"   ✅ GROQ_API_KEY: ***{groq_key[-4:]}")
else:
    print(f"   ⚠️  GROQ_API_KEY: No configurada")

if gemini_key:
    print(f"   ✅ GOOGLE_API_KEY: ***{gemini_key[-4:]}")
else:
    print(f"   ⚠️  GOOGLE_API_KEY: No configurada")

if not groq_key and not gemini_key:
    print("\n⚠️  WARNING: No hay ninguna API key configurada!")
    print("   Por favor configura al menos una en tu archivo .env:")
    print("   - GROQ_API_KEY=tu-api-key (Recomendado)")
    print("   - GOOGLE_API_KEY=tu-api-key (Alternativa)")
    
print("\n💡 Provider por defecto: Groq")
print("   Para cambiar a Gemini, especifica llm_provider='google_genai'")


# ============================================================================
# CLASES BASE
# ============================================================================

class RAGSystem:
    """
    Sistema RAG configurable con diferentes estrategias de fragmentación,
    recuperación y transformación de consultas.
    """
    
    def __init__(
        self,
        llm_model: str = "llama-3.3-70b-versatile",
        llm_provider: str = "groq",
        embedding_model: str = "sentence-transformers/all-mpnet-base-v2",
        collection_name: str = "greenpeace_rag",
        persist_directory: str = "./chroma_db"
    ):
        """
        Inicializa el sistema RAG con las configuraciones dadas.
        
        Args:
            llm_model: Nombre del modelo LLM
            llm_provider: Proveedor del LLM ("groq" o "google_genai")
            embedding_model: Modelo de embeddings local
            collection_name: Nombre de la colección en ChromaDB
            persist_directory: Directorio para persistir el vector store
        """
        print(f"\n🔧 Inicializando RAG System...")
        print(f"   - LLM Provider: {llm_provider}")
        print(f"   - LLM Model: {llm_model}")
        print(f"   - Embeddings: {embedding_model}")
        
        self.llm_provider = llm_provider
        self.llm_model = llm_model
        
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        self.vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=persist_directory
        )
        
        # Inicializar LLM según el proveedor
        if llm_provider == "groq":
            self.llm = init_chat_model(llm_model, model_provider="groq")
        elif llm_provider == "google_genai":
            self.llm = init_chat_model(llm_model, model_provider="google_genai")
        else:
            raise ValueError(f"Proveedor no soportado: {llm_provider}. Use 'groq' o 'google_genai'")
        
        self.documents = []
        
        print(f"   ✅ Sistema inicializado correctamente")
    
    def load_documents(self, docs_path: str = "greenpeace/docs") -> List[Document]:
        """Carga documentos PDF y Markdown de la carpeta especificada."""
        print(f"\n📚 Cargando documentos desde {docs_path}...")
        
        docs_dir = Path(docs_path)
        all_docs = []
        
        # Cargar PDFs
        pdf_files = list(docs_dir.glob("*.pdf"))
        print(f"   - Encontrados {len(pdf_files)} archivos PDF")
        
        for i, pdf_path in enumerate(pdf_files[:50], 1):  # Limitar a 50 para pruebas iniciales
            try:
                loader = PyPDFLoader(str(pdf_path))
                docs = loader.load()
                # Agregar metadata del filename
                for doc in docs:
                    doc.metadata["source_file"] = pdf_path.name
                    doc.metadata["doc_type"] = "pdf"
                all_docs.extend(docs)
                
                if i % 10 == 0:
                    print(f"   - Procesados {i}/{min(50, len(pdf_files))} PDFs...")
            except Exception as e:
                print(f"   ⚠️ Error cargando {pdf_path.name}: {str(e)}")
        
        # Cargar Markdowns
        md_files = list(docs_dir.glob("*.md"))
        print(f"   - Encontrados {len(md_files)} archivos Markdown")
        
        for md_path in md_files:
            try:
                with open(md_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                doc = Document(
                    page_content=content,
                    metadata={
                        "source_file": md_path.name,
                        "doc_type": "markdown"
                    }
                )
                all_docs.append(doc)
            except Exception as e:
                print(f"   ⚠️ Error cargando {md_path.name}: {str(e)}")
        
        print(f"   ✅ Total documentos cargados: {len(all_docs)}")
        return all_docs
    
    def split_documents(
        self,
        documents: List[Document],
        strategy: str = "recursive",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> List[Document]:
        """
        Fragmenta documentos usando diferentes estrategias.
        
        Estrategias disponibles:
        - 'recursive': RecursiveCharacterTextSplitter
        - 'character': CharacterTextSplitter
        - 'semantic': SemanticChunker
        - 'markdown': MarkdownHeaderTextSplitter
        """
        print(f"\n✂️ Fragmentando documentos...")
        print(f"   - Estrategia: {strategy}")
        print(f"   - Chunk size: {chunk_size}, Overlap: {chunk_overlap}")
        
        if strategy == "recursive":
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                length_function=len,
            )
            splits = splitter.split_documents(documents)
        
        elif strategy == "character":
            splitter = CharacterTextSplitter(
                separator="\n\n",
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                length_function=len,
            )
            splits = splitter.split_documents(documents)
        
        elif strategy == "semantic":
            splitter = SemanticChunker(
                self.embeddings,
                breakpoint_threshold_type="percentile",
                breakpoint_threshold_amount=95
            )
            splits = splitter.split_documents(documents)
        
        elif strategy == "markdown":
            # Solo para docs markdown
            md_docs = [d for d in documents if d.metadata.get("doc_type") == "markdown"]
            other_docs = [d for d in documents if d.metadata.get("doc_type") != "markdown"]
            
            headers_to_split_on = [("#", "H1"), ("##", "H2"), ("###", "H3")]
            md_splitter = MarkdownHeaderTextSplitter(
                headers_to_split_on=headers_to_split_on,
                strip_headers=False
            )
            
            md_splits = []
            for doc in md_docs:
                md_splits.extend(md_splitter.split_text(doc.page_content))
            
            # Fragmentar otros docs con recursive
            other_splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            other_splits = other_splitter.split_documents(other_docs)
            
            splits = md_splits + other_splits
        
        else:
            raise ValueError(f"Estrategia desconocida: {strategy}")
        
        print(f"   ✅ {len(documents)} documentos → {len(splits)} fragmentos")
        return splits
    
    def index(self, documents: List[Document], reset: bool = True, batch_size: int = 5000):
        """Indexa documentos en el vector store en batches para evitar límites de ChromaDB."""
        print(f"\n🔍 Indexando documentos en vector store...")
        
        if reset:
            print(f"   - Reiniciando colección...")
            self.vector_store.reset_collection()
        
        self.documents = documents
        total_docs = len(documents)
        
        # Dividir en batches si hay muchos documentos
        if total_docs > batch_size:
            print(f"   - Dividiendo {total_docs} documentos en batches de {batch_size}...")
            for i in range(0, total_docs, batch_size):
                batch = documents[i:i + batch_size]
                self.vector_store.add_documents(batch)
                print(f"   - Indexados {min(i + batch_size, total_docs)}/{total_docs} documentos...")
        else:
            self.vector_store.add_documents(documents)
        
        print(f"   ✅ {len(documents)} documentos indexados correctamente")
    
    def retrieve(self, query: str, k: int = 3, filter_dict: dict = None) -> List[Document]:
        """Recupera los k documentos más relevantes."""
        docs_with_scores = self.vector_store.similarity_search_with_score(
            query, k=k, filter=filter_dict
        )
        return [doc for doc, score in docs_with_scores]
    
    def retrieve_with_scores(self, query: str, k: int = 3, filter_dict: dict = None) -> List[Tuple[Document, float]]:
        """Recupera los k documentos más relevantes con sus scores."""
        return self.vector_store.similarity_search_with_score(
            query, k=k, filter=filter_dict
        )
    
    def generate(self, query: str, relevant_documents: List[Document]) -> str:
        """Genera respuesta basada en documentos relevantes."""
        prompt_template = PromptTemplate(
            input_variables=["query", "documents"],
            template="""You are a helpful assistant that answers questions based on the provided documents.

Question: {query}

Documents:
{documents}

Provide a clear and concise answer based only on the information in the documents above.
If the answer is not in the documents, say so."""
        )
        
        documents_text = "\n\n".join(
            f"Document {i+1}:\n{doc.page_content}"
            for i, doc in enumerate(relevant_documents)
        )
        
        prompt = prompt_template.format(query=query, documents=documents_text)
        ai_msg = self.llm.invoke([prompt])
        
        return ai_msg.content
    
    def answer(self, query: str, k: int = 3) -> str:
        """Pipeline completo: recuperar y generar respuesta."""
        relevant_documents = self.retrieve(query, k=k)
        answer = self.generate(query, relevant_documents)
        return answer


# ============================================================================
# GENERACIÓN DE DATASET SINTÉTICO
# ============================================================================

class TestsetGenerator:
    """Genera datasets sintéticos para evaluación del RAG."""
    
    def __init__(
        self, 
        llm_model: str = "llama-3.3-70b-versatile",
        llm_provider: str = "groq"
    ):
        """
        Inicializa el generador con un LLM.
        
        Args:
            llm_model: Nombre del modelo LLM
            llm_provider: Proveedor del LLM ("groq" o "google_genai")
        """
        self.llm_provider = llm_provider
        self.llm_model = llm_model
        
        if llm_provider == "groq":
            self.llm = init_chat_model(llm_model, model_provider="groq")
        elif llm_provider == "google_genai":
            self.llm = init_chat_model(llm_model, model_provider="google_genai")
        else:
            raise ValueError(f"Proveedor no soportado: {llm_provider}")
    
    def generate_question(self, context: str) -> str:
        """Genera una pregunta a partir de un contexto."""
        
        class GeneratedQuestion(BaseModel):
            question: str = Field(description="A generated question as a sentence")
        
        prompt_template = PromptTemplate(
            input_variables=["context"],
            template="""<instructions>
Here is some context:
<context>
{context}
</context>

<role>You are a teacher creating a quiz from a given context.</role>

<task>
Your task is to generate 1 question that can be answered using the provided context, following these rules:

<rules>
1. The question should make sense to humans even when read without the given context.
2. The question should be fully answered from the given context.
3. The question should be framed from a part of context that contains important information.
4. The answer to the question should not contain any links.
5. The question should be of moderate difficulty.
6. The question must be reasonable and must be understood and responded by humans.
7. Do not use phrases like 'provided context', etc. in the question.
8. Avoid framing questions using the word "and" that can be decomposed into more than one question.
9. The question should not contain more than 15 words, make use of abbreviations wherever possible.
</rules>

Output only the generated question with a "?" at the end, no other text or characters.
</task>
</instructions>"""
        )
        
        prompt = prompt_template.format(context=context)
        output = self.llm.with_structured_output(GeneratedQuestion).invoke([prompt])
        return output.question
    
    def generate_answer(self, context: str, question: str) -> str:
        """Genera respuesta a una pregunta usando el contexto."""
        
        class GeneratedAnswer(BaseModel):
            answer: str = Field(description="A generated answer as a sentence")
        
        prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""<instructions>
<role>You are an experienced QA Engineer for building large language model applications.</role>

<task>
It is your task to generate an answer to the following question <question>{question}</question> only based on the <context>{context}</context>

The output should be only the answer generated from the context.

<rules>
1. Only use the given context as a source for generating the answer.
2. Be as precise as possible with answering the question.
3. Be concise in answering the question and only answer the question at hand rather than adding extra information.
</rules>

Only output the generated answer as a sentence. No extra characters.
</task>
</instructions>"""
        )
        
        prompt = prompt_template.format(context=context, question=question)
        output = self.llm.with_structured_output(GeneratedAnswer).invoke([prompt])
        return output.answer
    
    def check_groundedness(self, context: str, question: str) -> Tuple[int, str]:
        """Verifica qué tan bien puede responderse la pregunta con el contexto."""
        
        class GroundnessCheck(BaseModel):
            explanation: str = Field(description="Explain your reasoning for the score")
            score: int = Field(description="Your evaluation, from 1 to 5", gt=0, lt=6)
        
        prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""<instructions>
<role>You are an experienced linguistics expert for building testsets for large language model applications.</role>

<task>
You will be given a context and a question related to that context.

Your task is to provide an evaluation of how well the given question can be answered using only the information provided in the context.

<rules>
Rate this on a scale from 1 to 5, where:
1 = The question cannot be answered at all based on the given context
2 = The context provides very little relevant information to answer the question
3 = The context provides some relevant information to partially answer the question
4 = The context provides substantial information to answer most aspects of the question
5 = The context provides all the information needed to fully and unambiguously answer the question
</rules>

<context>
{context}
</context>

<question>
{question}
</question>

Provide your reasoning and score.
</task>
</instructions>"""
        )
        
        prompt = prompt_template.format(context=context, question=question)
        output = self.llm.with_structured_output(GroundnessCheck).invoke([prompt])
        return output.score, output.explanation
    
    def generate_testset(
        self,
        documents: List[Document],
        num_questions: int = 75,
        min_groundedness_score: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Genera un conjunto de datos de prueba sintético.
        
        Returns:
            Lista de diccionarios con: question, answer, context
        """
        print(f"\n🧪 Generando dataset sintético de {num_questions} preguntas...")
        
        testset = []
        attempts = 0
        max_attempts = num_questions * 3  # Intentar hasta 3x para tener suficientes
        
        import random
        
        while len(testset) < num_questions and attempts < max_attempts:
            attempts += 1
            
            # Seleccionar documento aleatorio
            doc = random.choice(documents)
            context = doc.page_content
            
            # Si el contexto es muy corto, saltar
            if len(context) < 100:
                continue
            
            try:
                # Generar pregunta
                question = self.generate_question(context)
                
                # Verificar groundedness
                score, explanation = self.check_groundedness(context, question)
                
                if score >= min_groundedness_score:
                    # Generar respuesta
                    answer = self.generate_answer(context, question)
                    
                    testset.append({
                        "question": question,
                        "answer": answer,
                        "context": context,
                        "groundedness_score": score,
                        "source_file": doc.metadata.get("source_file", "unknown")
                    })
                    
                    if len(testset) % 10 == 0:
                        print(f"   - Generadas {len(testset)}/{num_questions} preguntas...")
            
            except Exception as e:
                print(f"   ⚠️ Error en intento {attempts}: {str(e)}")
                continue
        
        print(f"   ✅ Dataset generado con {len(testset)} preguntas")
        return testset


# ============================================================================
# EVALUACIÓN
# ============================================================================

class RAGEvaluator:
    """Evalúa un sistema RAG con diferentes métricas."""
    
    def __init__(
        self, 
        llm_model: str = "llama-3.3-70b-versatile",
        llm_provider: str = "groq"
    ):
        """
        Inicializa el evaluador con un LLM.
        
        Args:
            llm_model: Nombre del modelo LLM
            llm_provider: Proveedor del LLM ("groq" o "google_genai")
        """
        self.llm_provider = llm_provider
        self.llm_model = llm_model
        
        if llm_provider == "groq":
            self.llm = init_chat_model(llm_model, model_provider="groq")
        elif llm_provider == "google_genai":
            self.llm = init_chat_model(llm_model, model_provider="google_genai")
        else:
            raise ValueError(f"Proveedor no soportado: {llm_provider}")
    
    def evaluate_correctness(
        self,
        question: str,
        ground_truth_answer: str,
        answer: str
    ) -> Tuple[bool, str]:
        """Evalúa si la respuesta es correcta."""
        
        class CorrectnessGrade(BaseModel):
            explanation: str = Field(description="Explain your reasoning for the score")
            is_correct: bool = Field(description="True if the answer is correct, False otherwise")
        
        prompt_template = PromptTemplate(
            input_variables=["question", "ground_truth_answer", "answer"],
            template="""<instructions>
<role>You are a teacher grading a quiz.</role>

<task>
You will be given a QUESTION, the GROUND TRUTH (correct) ANSWER, and the STUDENT ANSWER.

<rules>
1. Grade the student answers based ONLY on their factual accuracy relative to the ground truth answer.
2. Ensure that the student answer does not contain any conflicting statements.
3. It is OK if the student answer contains more information than the ground truth answer, as long as it is factually accurate.

Correctness criteria:
- True: the student's answer meets all of the criteria
- False: the student's answer does not meet all of the criteria
</rules>

<question>QUESTION: {question}</question>
<ground_truth_answer>GROUND TRUTH: {ground_truth_answer}</ground_truth_answer>
<answer>STUDENT ANSWER: {answer}</answer>
</task>
</instructions>"""
        )
        
        prompt = prompt_template.format(
            question=question,
            ground_truth_answer=ground_truth_answer,
            answer=answer
        )
        output = self.llm.with_structured_output(CorrectnessGrade).invoke([prompt])
        return output.is_correct, output.explanation
    
    def evaluate_relevance(self, question: str, answer: str) -> Tuple[bool, str]:
        """Evalúa si la respuesta es relevante a la pregunta."""
        
        class RelevanceGrade(BaseModel):
            explanation: str = Field(description="Explain your reasoning")
            is_relevant: bool = Field(description="True if relevant, False otherwise")
        
        prompt_template = PromptTemplate(
            input_variables=["question", "answer"],
            template="""<instructions>
<role>You are a teacher grading a quiz.</role>

<task>
You will be given a QUESTION and a STUDENT ANSWER.

<rules>
1. Ensure the STUDENT ANSWER is concise and relevant to the QUESTION
2. Ensure the STUDENT ANSWER helps to answer the QUESTION

Relevance criteria:
- True: the answer meets all criteria
- False: the answer does not meet all criteria
</rules>

<question>QUESTION: {question}</question>
<answer>STUDENT ANSWER: {answer}</answer>
</task>
</instructions>"""
        )
        
        prompt = prompt_template.format(question=question, answer=answer)
        output = self.llm.with_structured_output(RelevanceGrade).invoke([prompt])
        return output.is_relevant, output.explanation
    
    def evaluate_grounding(self, documents: List[Document], answer: str) -> Tuple[bool, str]:
        """Evalúa si la respuesta está fundamentada en los documentos."""
        
        class GroundedGrade(BaseModel):
            explanation: str = Field(description="Explain your reasoning")
            is_grounded: bool = Field(description="True if grounded, False otherwise")
        
        prompt_template = PromptTemplate(
            input_variables=["doc_string", "answer"],
            template="""<instructions>
<role>You are a teacher grading a quiz.</role>

<task>
You will be given FACTS and a STUDENT ANSWER.

<rules>
1. Ensure the STUDENT ANSWER is grounded in the FACTS.
2. Ensure the STUDENT ANSWER does not contain "hallucinated" information outside the scope of the FACTS.

Grounded criteria:
- True: the answer is grounded in the facts
- False: the answer contains information not in the facts
</rules>

<facts>FACTS: {doc_string}</facts>
<answer>STUDENT ANSWER: {answer}</answer>
</task>
</instructions>"""
        )
        
        doc_string = "\n\n".join(doc.page_content for doc in documents)
        prompt = prompt_template.format(doc_string=doc_string, answer=answer)
        output = self.llm.with_structured_output(GroundedGrade).invoke([prompt])
        return output.is_grounded, output.explanation
    
    def evaluate_retrieval_relevance(
        self,
        question: str,
        documents: List[Document]
    ) -> Tuple[bool, str]:
        """Evalúa si los documentos recuperados son relevantes a la pregunta."""
        
        class RetrievalRelevanceGrade(BaseModel):
            explanation: str = Field(description="Explain your reasoning")
            is_relevant: bool = Field(description="True if relevant, False otherwise")
        
        prompt_template = PromptTemplate(
            input_variables=["doc_string", "question"],
            template="""<instructions>
<role>You are a teacher grading a quiz.</role>

<task>
Your task is to assess the relevance of retrieved documents to a given QUESTION.

<rules>
1. Identify if documents are completely unrelated to the QUESTION
2. If documents contain ANY keywords or semantic meaning related to the question, consider them relevant
3. It is OK if documents have SOME unrelated information as long as rule 2 is met

Relevance criteria:
- True: documents contain keywords or semantic meaning related to the question
- False: documents are completely unrelated to the question
</rules>

<facts>{doc_string}</facts>
<question>{question}</question>
</task>
</instructions>"""
        )
        
        doc_string = "\n\n".join(doc.page_content for doc in documents)
        prompt = prompt_template.format(doc_string=doc_string, question=question)
        output = self.llm.with_structured_output(RetrievalRelevanceGrade).invoke([prompt])
        return output.is_relevant, output.explanation
    
    def evaluate_testset(
        self,
        rag_system: RAGSystem,
        testset: List[Dict[str, Any]],
        k: int = 3,
        experiment_name: str = "baseline"
    ) -> Dict[str, Any]:
        """
        Evalúa el sistema RAG en todo el testset.
        
        Returns:
            Diccionario con métricas agregadas y resultados por pregunta
        """
        print(f"\n📊 Evaluando experimento: {experiment_name}")
        print(f"   - Testset: {len(testset)} preguntas")
        print(f"   - k={k}")
        
        results = []
        metrics = {
            "correctness": [],
            "relevance": [],
            "grounding": [],
            "retrieval_relevance": []
        }
        
        for i, test_case in enumerate(testset, 1):
            question = test_case["question"]
            ground_truth = test_case["answer"]
            
            try:
                # Recuperar documentos
                retrieved_docs = rag_system.retrieve(question, k=k)
                
                # Generar respuesta
                generated_answer = rag_system.generate(question, retrieved_docs)
                
                # Evaluar métricas
                is_correct, correct_exp = self.evaluate_correctness(
                    question, ground_truth, generated_answer
                )
                is_relevant, relevant_exp = self.evaluate_relevance(
                    question, generated_answer
                )
                is_grounded, grounded_exp = self.evaluate_grounding(
                    retrieved_docs, generated_answer
                )
                is_ret_relevant, ret_relevant_exp = self.evaluate_retrieval_relevance(
                    question, retrieved_docs
                )
                
                # Guardar resultados
                result = {
                    "question": question,
                    "ground_truth": ground_truth,
                    "generated_answer": generated_answer,
                    "correctness": is_correct,
                    "relevance": is_relevant,
                    "grounding": is_grounded,
                    "retrieval_relevance": is_ret_relevant,
                    "correctness_explanation": correct_exp,
                    "relevance_explanation": relevant_exp,
                    "grounding_explanation": grounded_exp,
                    "retrieval_relevance_explanation": ret_relevant_exp,
                    "retrieved_docs_count": len(retrieved_docs)
                }
                results.append(result)
                
                # Agregar a métricas
                metrics["correctness"].append(int(is_correct))
                metrics["relevance"].append(int(is_relevant))
                metrics["grounding"].append(int(is_grounded))
                metrics["retrieval_relevance"].append(int(is_ret_relevant))
                
                if i % 10 == 0:
                    print(f"   - Evaluadas {i}/{len(testset)} preguntas...")
            
            except Exception as e:
                print(f"   ⚠️ Error en pregunta {i}: {str(e)}")
                continue
        
        # Calcular métricas agregadas
        aggregated_metrics = {
            "experiment_name": experiment_name,
            "k": k,
            "total_questions": len(results),
            "correctness": sum(metrics["correctness"]) / len(metrics["correctness"]) * 100 if metrics["correctness"] else 0,
            "relevance": sum(metrics["relevance"]) / len(metrics["relevance"]) * 100 if metrics["relevance"] else 0,
            "grounding": sum(metrics["grounding"]) / len(metrics["grounding"]) * 100 if metrics["grounding"] else 0,
            "retrieval_relevance": sum(metrics["retrieval_relevance"]) / len(metrics["retrieval_relevance"]) * 100 if metrics["retrieval_relevance"] else 0,
        }
        
        print(f"\n   ✅ Evaluación completada:")
        print(f"      - Correctness: {aggregated_metrics['correctness']:.2f}%")
        print(f"      - Relevance: {aggregated_metrics['relevance']:.2f}%")
        print(f"      - Grounding: {aggregated_metrics['grounding']:.2f}%")
        print(f"      - Retrieval Relevance: {aggregated_metrics['retrieval_relevance']:.2f}%")
        
        return {
            "aggregated_metrics": aggregated_metrics,
            "detailed_results": results
        }


# ============================================================================
# FUNCIONES PRINCIPALES
# ============================================================================

def save_json(data: Any, filepath: str):
    """Guarda datos en formato JSON."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"   💾 Guardado: {filepath}")


def load_json(filepath: str) -> Any:
    """Carga datos desde formato JSON."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


if __name__ == "__main__":
    # Verificar API key
    if not os.environ.get("GOOGLE_API_KEY"):
        print("⚠️ WARNING: GOOGLE_API_KEY no está configurada")
        print("   Por favor, configura tu API key de Gemini")
        print("   Puedes hacerlo con: export GOOGLE_API_KEY='tu-api-key'")
        exit(1)
    
    print("\n🚀 Iniciando pipeline del trabajo final...")
    print(f"   Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

