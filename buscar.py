import os
import chromadb
import tiktoken
from dotenv import load_dotenv

load_dotenv()

# Inicializar ChromaDB apuntando a la misma base de datos local
client = chromadb.PersistentClient(path="./database")

try:
    collection = client.get_collection(name="articulos_tech")
except Exception:
    print("❌ No se encontró la colección. Recuerda ejecutar primero 'python indexar.py'")
    exit()

def buscar(query: str, n_resultados: int = 3):
    """
    Busca los N documentos más similares en ChromaDB basándose en la query.
    Devuelve los resultados con el score de similitud por coseno.
    """
    # Realizamos la consulta en la base de datos vectorial
    resultados = collection.query(
        query_texts=[query],
        n_results=n_resultados
    )
    
    lista_resultados = []
    
    # Si ChromaDB ha encontrado documentos, extraemos los datos de las listas internas
    if resultados["documents"] and resultados["documents"][0]:
        documentos = resultados["documents"][0]
        metadatas = resultados["metadatas"][0]
        ids = resultados["ids"][0]
        distancias = resultados["distances"][0]
        
        for i in range(len(documentos)):
            # ChromaDB en espacio 'cosine' devuelve la distancia de coseno (0 = idéntico, 1 = opuesto)
            # Para obtener el score de similitud (donde 1 es máxima similitud), restamos: 1 - distancia
            score_similitud = 1 - distancias[i]
            
            lista_resultados.append({
                "id": ids[i],
                "titulo": metadatas[i]["titulo"],
                "contenido": documentos[i],
                "score": round(score_similitud, 4)
            })
            
    return lista_resultados

if __name__ == "__main__":
    # Las 4 queries obligatorias que exige el enunciado de la Parte 2
    queries_prueba = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje"
    ]
    
    print("🚀 Ejecutando pruebas de búsqueda semántica...")
    
    for q in queries_prueba:
        print("\n" + "="*70)
        print(f"🔍 QUERY: \"{q}\"")
        print("="*70)
        
        resultados_busqueda = buscar(q, n_resultados=3)
        
        for idx, res in enumerate(resultados_busqueda, 1):
            print(f"  🥈 Posición #{idx} | Similitud Score: {res['score']}")
            print(f"  📌 [ID {res['id']}] Título: {res['titulo']}")
            print(f"  📖 Contenido: {res['contenido']}\n")