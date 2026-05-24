import os
import chromadb
from fastapi import FastAPI, Query

# ==========================================
# 1. CONFIGURACIÓN DE CHROMADB E INDEXACIÓN INCREMENTAL
# ==========================================

chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Creamos o recuperamos la colección
coleccion = chroma_client.get_or_create_collection(
    name="articulos_tech", 
    metadata={"hnsw:space": "cosine"}
)

# Dataset original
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

print("🔄 Comprobando estado de la base de datos (Indexación Incremental)...")

# Obtenemos los IDs que ya están guardados en la BD para evitar duplicados
datos_existentes = coleccion.get()
ids_existentes = set(datos_existentes['ids'])

articulos_nuevos = 0
for art in articulos:
    # Bonus: Verificación incremental. Si el ID ya existe, nos lo saltamos.
    if art["id"] not in ids_existentes:
        # Bonus: Para buscar por título Y contenido, unimos ambos campos en el texto indexado
        texto_completo = f"Título: {art['titulo']}. Contenido: {art['contenido']}"
        
        coleccion.add(
            ids=[art["id"]],
            documents=[texto_completo],
            metadatas=[{"titulo": art["titulo"]}]
        )
        print(f"📥 Nuevo artículo indexado: {art['titulo']}")
        articulos_nuevos += 1

if articulos_nuevos == 0:
    print("✅ Todos los artículos ya estaban indexados. No se realizaron cambios.")
else:
    print(f"✨ Indexación completada. Se añadieron {articulos_nuevos} nuevos documentos.")


# ==========================================
# 2. CREACIÓN DEL ENDPOINT CON FASTAPI
# ==========================================

app = FastAPI(
    title="Motor de Búsqueda Semántica",
    description="API para buscar artículos de tecnología utilizando embeddings locales y ChromaDB."
)

@app.get("/buscar")
def buscar_endpoint(q: str = Query(..., description="Texto a buscar semánticamente"), n: int = 3):
    """
    Endpoint GET para realizar búsquedas semánticas sobre los artículos guardados.
    """
    if not q:
        return {"error": "Debes proporcionar un término de búsqueda en el parámetro 'q'"}
        
    # Realizamos la consulta cruzando contra el texto indexado (que incluye título y contenido)
    resultados = coleccion.query(
        query_texts=[q],
        n_results=n
    )
    
    # Formatear la respuesta JSON para que sea limpia y legible
    respuesta_final = []
    
    # Extraemos las listas de ChromaDB
    documentos = resultados['documents'][0]
    metadatas = resultados['metadatas'][0]
    distancias = resultados['distances'][0]
    ids = resultados['ids'][0]
    
    for i in range(len(documentos)):
        respuesta_final.append({
            "id": ids[i],
            "titulo": metadatas[i]['titulo'],
            "texto_indexado": documentos[i],
            "score_similitud": round(1 - distancias[i], 4)
        })
        
    return {
        "query_buscada": q,
        "total_resultados": len(respuesta_final),
        "resultados": respuesta_final
    }

@app.get("/")
def index():
    return {"mensaje": "API del Motor de Búsqueda activa. Visita /docs para probarla en la interfaz interactiva."}