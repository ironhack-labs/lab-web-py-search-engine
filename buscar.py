import chromadb

# 1. Conectar al cliente persistente donde guardamos los datos
chroma_client = chromadb.PersistentClient(path="././chroma_db")

# 2. Recuperar la colección existente
# Importante: ChromaDB detectará automáticamente el modelo local usado en la indexación
coleccion = chroma_client.get_collection(name="articulos_tech")

# 3. Definición de la función de búsqueda
def buscar(query, n_resultados=3):
    print(f"\n🔍 Buscando: '{query}'")
    print("-" * 50)
    
    # Realizamos la consulta en ChromaDB
    # El parámetro 'query_texts' recibe strings y ChromaDB los convierte a vectores internamente
    resultados = coleccion.query(
        query_texts=[query],
        n_results=n_resultados
    )
    
    # Extraemos los datos estructurándolos de los arrays devueltos por ChromaDB
    # Nota: ChromaDB devuelve una lista de listas (porque permite buscar múltiples queries a la vez)
    documentos = resultados['documents'][0]
    metadatas = resultados['metadatas'][0]
    distancias = resultados['distances'][0]
    ids = resultados['ids'][0]
    
    # Mostrar resultados formateados
    for i in range(len(documentos)):
        titulo = metadatas[i]['titulo']
        contenido = documentos[i]
        id_doc = ids[i]
        
        # Como usamos la distancia coseno (cosine):
        # - Distancia 0 significa identidad perfecta (mismo texto).
        # - Distancia cercana a 0 significa alta similitud.
        # Para que sea más intuitivo para el usuario, convertimos la distancia en un "Score de Similitud"
        score_similitud = 1 - distancias[i]
        
        print(f"📌 [{i+1}] {titulo} (ID: {id_doc})")
        print(f"   💡 Similitud: {score_similitud:.4f} (Distancia: {distancias[i]:.4f})")
        print(f"   📝 Contenido: {contenido}\n")

# 4. Pruebas automáticas solicitadas en el laboratorio
if __name__ == "__main__":
    queries_prueba = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje"
    ]
    
    print("=== PROBANDO MOTOR DE BÚSQUEDA SEMÁNTICA ===")
    for q in queries_prueba:
        buscar(q, n_resultados=3)