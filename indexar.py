import os
from dotenv import load_dotenv
from openai import OpenAI
import chromadb
import tiktoken

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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

MODELO_EMBEDDING = "text-embedding-3-small"

# Precio estimado para calcular coste.
# El README pide coste estimado, no precisión fiscal nivel Hacienda.
COSTE_POR_1M_TOKENS = 0.02

chroma_client = chromadb.PersistentClient(path="chroma_db")

coleccion = chroma_client.get_or_create_collection(
    name="articulos",
    metadata={"hnsw:space": "cosine"}
)


def contar_tokens(texto):
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(texto))


def crear_embedding(texto):
    respuesta = client.embeddings.create(
        model=MODELO_EMBEDDING,
        input=texto
    )

    return respuesta.data[0].embedding


total_tokens = 0

for articulo in articulos:
    contenido = articulo["contenido"]

    tokens = contar_tokens(contenido)
    total_tokens += tokens

    embedding = crear_embedding(contenido)

    coleccion.add(
        ids=[articulo["id"]],
        documents=[contenido],
        embeddings=[embedding],
        metadatas=[{
            "id": articulo["id"],
            "titulo": articulo["titulo"]
        }]
    )

    print(f"Artículo indexado: {articulo['titulo']}")
    print(f"Tokens: {tokens}")
    print("-" * 40)

coste_estimado = (total_tokens / 1_000_000) * COSTE_POR_1M_TOKENS

print("Indexación completada")
print(f"Tokens procesados: {total_tokens}")
print(f"Coste estimado: ${coste_estimado:.8f}")