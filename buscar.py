import os
import sys
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions

# Cargar variables de entorno
load_dotenv()

def obtener_embedding_function():
    """
    Retorna la misma función de embedding configurada en indexar.py para asegurar compatibilidad.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key.strip() and not api_key.startswith("tu-clave"):
        return embedding_functions.OpenAIEmbeddingFunction(
            api_key=api_key,
            model_name="text-embedding-3-small"
        )
    else:
        return embedding_functions.DefaultEmbeddingFunction()

def buscar(query, n_resultados=3):
    """
    Busca los N documentos más similares en ChromaDB para una consulta dada.
    """
    # Inicializar cliente persistente
    client = chromadb.PersistentClient(path="./db")
    
    # Obtener función de embedding
    embedding_fn = obtener_embedding_function()
    
    try:
        # Obtener colección existente
        collection = client.get_collection(
            name="articulos_tecnologia",
            embedding_function=embedding_fn
        )
    except Exception as e:
        print(f"Error al abrir la colección: {e}")
        print("¿Has ejecutado primero 'python indexar.py'?")
        return []

    # Realizar consulta
    results = collection.query(
        query_texts=[query],
        n_results=n_resultados
    )

    # Formatear resultados
    resultados_formateados = []
    
    if not results or not results['ids'] or len(results['ids'][0]) == 0:
        return []

    # Extraer datos de la consulta de ChromaDB
    ids = results['ids'][0]
    documentos = results['documents'][0]
    metadatos = results['metadatas'][0]
    distancias = results['distances'][0]

    for i in range(len(ids)):
        # Convertir distancia a una puntuación de similitud aproximada
        # ChromaDB usa por defecto L2 (distancia euclidiana al cuadrado). 
        # Similitud = 1 / (1 + distancia) es un buen mapeo para L2, 
        # donde 1.0 es idéntico y disminuye hacia 0.
        score_similitud = 1 / (1 + distancias[i])
        
        resultados_formateados.append({
            "id": ids[i],
            "titulo": metadatos[i].get("titulo", "Sin título"),
            "contenido": documentos[i],
            "score": round(score_similitud, 4),
            "distancia": round(distancias[i], 4)
        })
        
    return resultados_formateados

def ejecutar_pruebas():
    queries_prueba = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje"
    ]
    
    print("\n" + "="*80)
    print(" EJECUTANDO BÚSQUEDAS DE PRUEBA DE LA PARTE 2 ".center(80, "="))
    print("="*80)
    
    for idx, query in enumerate(queries_prueba, 1):
        print(f"\nBúsqueda #{idx}: \"{query}\"")
        print("-" * 50)
        resultados = buscar(query, n_resultados=3)
        
        if not resultados:
            print("No se encontraron resultados.")
            continue
            
        for i, res in enumerate(resultados, 1):
            print(f" {i}. [{res['id']}] {res['titulo']} (Score: {res['score']})")
            print(f"    Contenido: {res['contenido'][:120]}...")
            print()

if __name__ == "__main__":
    ejecutar_pruebas()
