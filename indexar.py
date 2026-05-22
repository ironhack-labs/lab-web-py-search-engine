import os
import sys
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
import tiktoken

# Cargar variables de entorno
load_dotenv()

# Colección de artículos de tecnología especificados en el laboratorio
ARTICULOS = [
    {"id": "1", "titulo": "FastAPI vs Flask", "contenido": "FastAPI ofrece validación automática con Pydantic, documentación Swagger integrada y mejor rendimiento asíncrono que Flask."},
    {"id": "2", "titulo": "React vs Vue", "contenido": "React tiene un ecosistema más grande y es mantenido por Meta. Vue tiene una curva de aprendizaje más suave y una sintaxis más intuitiva."},
    {"id": "3", "titulo": "PostgreSQL para principiantes", "contenido": "PostgreSQL es una base de datos relacional open source con soporte para JSON, búsqueda de texto completo y extensiones como pgvector."},
    {"id": "4", "titulo": "Introducción a los LLMs", "contenido": "Los Large Language Models son redes neuronales entrenadas para predecir la siguiente palabra. GPT-4, Claude y Gemini son ejemplos populares."},
    {"id": "5", "titulo": "Despliegue con Docker", "contenido": "Docker permite empaquetar aplicaciones en contenedores que se ejecutan de forma consistente en cualquier entorno."},
    {"id": "6", "titulo": "Autenticación JWT", "contenido": "JSON Web Tokens permiten transmitir información verificada entre partes. Se usan para autenticación stateless en APIs REST."},
    {"id": "7", "titulo": "LangChain para agentes", "contenido": "LangChain simplifica la construcción de aplicaciones con LLMs, proporcionando abstracciones para cadenas, agentes y memoria."},
    {"id": "8", "titulo": "Python vs JavaScript para IA", "contenido": "Python domina el ecosistema de IA gracias a librerías como NumPy, PyTorch y HuggingFace. JavaScript tiene opciones como TensorFlow.js pero es menos maduro."},
]

def obtener_embedding_function():
    """
    Retorna la función de embedding configurada. Usa OpenAI si hay API Key,
    de lo contrario utiliza el modelo local por defecto de ChromaDB.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key.strip() and not api_key.startswith("tu-clave"):
        print("Using OpenAI Embedding Function (text-embedding-3-small)")
        return embedding_functions.OpenAIEmbeddingFunction(
            api_key=api_key,
            model_name="text-embedding-3-small"
        ), True
    else:
        print("Using Local Default Embedding Function (SentenceTransformer)")
        return embedding_functions.DefaultEmbeddingFunction(), False

def calcular_tokens_y_coste(textos, usar_openai=False):
    """
    Calcula los tokens utilizando tiktoken y estima el coste si se usa OpenAI.
    """
    enc = tiktoken.get_encoding("cl100k_base")
    total_tokens = 0
    for texto in textos:
        total_tokens += len(enc.encode(texto))
    
    # Coste estimado de text-embedding-3-small: $0.02 por 1 millón de tokens ($0.00002 por 1k tokens)
    coste_estimado = (total_tokens / 1000) * 0.00002 if usar_openai else 0.0
    return total_tokens, coste_estimado

def indexar_articulos():
    print("=== Iniciando Proceso de Indexación ===")
    
    # Obtener función de embedding
    embedding_fn, usar_openai = obtener_embedding_function()
    
    # Inicializar cliente de ChromaDB persistente en el directorio ./db
    client = chromadb.PersistentClient(path="./db")
    
    # Crear o recuperar la colección
    # Nota: Usamos la función de embedding personalizada para esta colección
    collection = client.get_or_create_collection(
        name="articulos_tecnologia",
        embedding_function=embedding_fn
    )
    
    # Obtener los IDs ya existentes en la base de datos para la indexación incremental
    datos_existentes = collection.get()
    ids_existentes = set(datos_existentes['ids'])
    print(f"Artículos actualmente indexados en la DB: {len(ids_existentes)}")
    
    # Filtrar artículos nuevos
    articulos_nuevos = [art for art in ARTICULOS if art["id"] not in ids_existentes]
    
    if not articulos_nuevos:
        print("Incremental: Todos los artículos ya están indexados. No se requiere acción.")
        return
    
    print(f"Detectados {len(articulos_nuevos)} artículos nuevos para indexar.")
    
    # Preparar datos para ChromaDB
    ids = [art["id"] for art in articulos_nuevos]
    documentos = [art["contenido"] for art in articulos_nuevos]
    
    # El bonus requiere buscar también por título, guardamos título y contenido combinados como metadatos
    # Metadatos para filtrar o buscar
    metadatos = [{"titulo": art["titulo"], "id": art["id"]} for art in articulos_nuevos]
    
    # Calcular tokens y costes
    tokens, coste = calcular_tokens_y_coste(documentos, usar_openai=usar_openai)
    print(f"Tokens a procesar: {tokens}")
    if usar_openai:
        print(f"Coste estimado de OpenAI Embeddings: ${coste:.7f} USD")
    else:
        print("Coste estimado: $0.00 USD (Procesamiento local gratuito)")
    
    # Agregar a ChromaDB
    collection.add(
        ids=ids,
        documents=documentos,
        metadatas=metadatos
    )
    
    print(f"¡Indexación exitosa! {len(articulos_nuevos)} nuevos artículos indexados correctamente.")

if __name__ == "__main__":
    indexar_articulos()
