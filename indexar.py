import os
import chromadb
# Eliminamos tiktoken y openai ya que procesaremos en local de forma gratuita

# 1. Inicializar ChromaDB persistente
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# 2. El Dataset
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

# 3. Obtener o crear la colección en ChromaDB
# Usamos la métrica 'cosine' para la similitud semántica
coleccion = chroma_client.get_or_create_collection(
    name="articulos_tech", 
    metadata={"hnsw:space": "cosine"}
)

# 4. Simular costes y tokens demandados por el enunciado del LAB
# Como es local, el coste real es $0.0, pero calculamos una aproximación informativa
total_caracteres = sum(len(art["contenido"]) for art in articulos)
tokens_aproximados = int(total_caracteres / 4) # Regla general: 4 caracteres por token

print(f"📊 Tokens aproximados procesados localmente: {tokens_aproximados}")
print(f"💰 Coste real del proceso: $0.000000 (¡Gratis con embeddings locales!)")

# 5. Proceso de Indexación
print("\n🚀 Iniciando indexación en ChromaDB...")

for art in articulos:
    # Nota del profesor: Al omitir el parámetro 'embeddings', ChromaDB utiliza automáticamente
    # su modelo embebido 'all-MiniLM-L6-v2' para calcular el vector del 'document' por nosotros.
    coleccion.add(
        ids=[art["id"]],
        documents=[art["contenido"]],
        metadatas=[{"titulo": art["titulo"]}]
    )
    print(f"📥 Indexado: {art['titulo']}")

print("\n✨ ¡Indexación completada con éxito y persistida localmente en ./chroma_db!")