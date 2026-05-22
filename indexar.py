from sentence_transformers import SentenceTransformer
import chromadb
import tiktoken

# ── Artículos del lab ──────────────────────────────────────────────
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

# ── Modelo de embeddings (gratis, corre en tu ordenador) ───────────
print("Cargando modelo de embeddings...")
modelo = SentenceTransformer("all-MiniLM-L6-v2")

# ── ChromaDB (base de datos vectorial local) ───────────────────────
cliente_chroma = chromadb.PersistentClient(path="./chroma_db")

# Borra la colección si ya existe (para no duplicar)
try:
    cliente_chroma.delete_collection("articulos")
except:
    pass

coleccion = cliente_chroma.create_collection("articulos")

# ── Crear embeddings e indexar ─────────────────────────────────────
print("Creando embeddings e indexando artículos...")

textos   = [a["contenido"] for a in articulos]
ids      = [a["id"]        for a in articulos]
metadatos = [{"titulo": a["titulo"], "id": a["id"]} for a in articulos]

embeddings = modelo.encode(textos).tolist()

coleccion.add(
    ids=ids,
    embeddings=embeddings,
    documents=textos,
    metadatas=metadatos,
)

# ── Contar tokens y coste estimado ────────────────────────────────
enc = tiktoken.get_encoding("cl100k_base")
total_tokens = sum(len(enc.encode(t)) for t in textos)
coste_estimado = total_tokens / 1_000_000 * 0.02  # precio text-embedding-3-small

print(f"\n✅ {len(articulos)} artículos indexados en ChromaDB")
print(f"📊 Tokens procesados: {total_tokens}")
print(f"💰 Coste estimado (si fuera OpenAI): ${coste_estimado:.6f}")