import os
import chromadb
import tiktoken
from dotenv import load_dotenv

load_dotenv()

# Precios simulados basados en tu ejemplo (Tarifa text-embedding-3-small)
PRICING_EMBEDDING = {
    "text-embedding-3-small": 0.02  # $0.02 por cada 1,000,000 de tokens
}

# Dataset oficial del laboratorio
articulos = [
    {"id": "1", "titulo": "FastAPI vs Flask", "contenido": "FastAPI ofrece validación automática con Pydantic, documentación Swagger integrada y mejor rendimiento asíncrono que Flask."},
    {"id": "2", "titulo": "React vs Vue", "contenido": "React tiene un ecosistema más grande y es mantenido por Meta. Vue tiene una curva de aprendizaje más suave y una sintaxis más intuitiva."},
    {"id": "3", "titulo": "PostgreSQL para principiantes", "contenido": "PostgreSQL es una base de datos relacional open source con soporte para JSON, búsqueda de texto completo y extensiones como pgvector."},
    {"id": "4", "titulo": "Introducción a los LLMs", "contenido": "Los Large Language Models son redes neuronales entrenadas para predecir la siguiente palabra. GPT-4, Claude y Gemini son ejemplos populares."},
    {"id": "5", "titulo": "Despliegue con Docker", "contenido": "Docker permite empaquetar aplicaciones en contenedores que se ejecutan de forma consistente en cualquier entorno."},
    {"id": "6", "titulo": "Autenticación JWT", "contenido": "JSON Web Tokens permiten transmitir información verificada entre partes. Se usan para autenticación stateless en APIs REST."},
    {"id": "7", "titulo": "LangChain para agentes", "contenido": "LangChain simplifica la construcción de aplicaciones con LLMs, proporcionando abstracciones para cadenas, agentes y memoria."},
    {"id": "8", "titulo": "Python vs JavaScript para IA", "contenido": "Python domina el ecosistema de IA gracias a librerías como NumPy, PyTorch y HuggingFace. JavaScript tiene opciones como TensorFlow.js pero es menos maduro."},
]

# Inicializar ChromaDB persistente en la carpeta ./database
client = chromadb.PersistentClient(path="./database")

# Al no pasarle ninguna "embedding_function", ChromaDB utiliza automáticamente
# su modelo interno por defecto (ONNX miniLM-L6-v2), que es rápido, local y gratis.
collection = client.get_or_create_collection(
    name="articulos_tech",
    metadata={"hnsw:space": "cosine"} # Similitud por coseno como pide el lab
)

def calcular_tokens_y_coste(textos: list[str]) -> tuple[int, float]:
    """Cuenta los tokens con tiktoken y estima el coste simulado de OpenAI"""
    enc = tiktoken.get_encoding("cl100k_base")
    total_tokens = sum(len(enc.encode(t)) for t in textos)
    coste_usd = (total_tokens / 1_000_000) * PRICING_EMBEDDING["text-embedding-3-small"]
    return total_tokens, coste_usd

def indexar_contenido():
    print("🧠 Analizando textos con Tiktoken...")
    contenidos = [art["contenido"] for art in articulos]
    tokens, coste = calcular_tokens_y_coste(contenidos)
    
    print(f"📊 Tokens totales detectados: {tokens}")
    print(f"💰 Coste estimado (Simulación OpenAI): ${coste:.8f}")
    print("--------------------------------------------------")
    
    documents = []
    metadatas = []
    ids = []
    
    for art in articulos:
        # BONUS: Indexación incremental (Evita duplicados)
        existente = collection.get(ids=[art["id"]])
        if existente and existente["ids"]:
            print(f"⚠️ El artículo '{art['titulo']}' ya está indexado. Saltando...")
            continue
            
        documents.append(art["contenido"])
        ids.append(art["id"])
        metadatas.append({"titulo": art["titulo"]})
    
    if ids:
        # ChromaDB se encarga de vectorizar los documentos en local de forma automática
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"✅ ¡Éxito! Se han indexado {len(ids)} artículos localmente.")
    else:
        print("🔄 Base de datos al día. No hay artículos nuevos.")

if __name__ == "__main__":
    indexar_contenido()