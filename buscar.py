import os # Proporciona acceso a funcionalidades del sistema
import chromadb # Cliente de la base de datos vectorial
from chromadb.utils import embedding_functions # Importamos para usar el mismo modelo local de embeddings

def buscar(query, n_resultados=3, titulo_contiene=None):
    # Función que recibe una consulta de texto, límite de resultados y un filtro opcional por título
    
    # Nos conectamos a la base de datos almacenada físicamente en la carpeta ./chroma_data
    chroma_client = chromadb.PersistentClient(path="./chroma_data")
    
    # Volvemos a inicializar el mismo modelo de IA local que convierte texto en números vectoriales
    local_ef = embedding_functions.DefaultEmbeddingFunction()
    
    # Accedemos a nuestra colección "articulos_tech"
    coleccion = chroma_client.get_or_create_collection(
        name="articulos_tech",
        embedding_function=local_ef # Es vital pasar la misma función para que las matemáticas coincidan con la indexación
    )
    
    where_clause = None # Variable para almacenar el filtro de metadatos (si existe)
    
    # Si el usuario mandó un filtro por título (Bonus)...
    if titulo_contiene:
        # Preparamos una sintaxis de filtro especial que entiende ChromaDB ($contains)
        where_clause = {"titulo": {"$contains": titulo_contiene}}
    
    # Ejecutamos la consulta semántica en ChromaDB
    # ChromaDB internamente convertirá el 'query' en un vector y medirá distancias con los demás
    resultados = coleccion.query(
        query_texts=[query], # Pasamos el texto ingresado en forma de array
        n_results=n_resultados, # Pedimos solo los N más cercanos
        where=where_clause, # Aplicamos el filtro de metadatos (puede ser None, lo que significa "sin filtros")
        include=["metadatas", "documents", "distances"] # Pedimos que nos devuelva esta información extra
    )
    
    # Extraemos el primer (y único) lote de resultados de la posición 0 del array
    # ya que solo enviamos una única consulta ('query') al motor
    documentos = resultados['documents'][0] # Textos de los artículos encontrados
    metadatos = resultados['metadatas'][0] # Títulos de los artículos
    distancias = resultados['distances'][0] # Qué tan lejos matemáticamente están de nuestra búsqueda original
    
    print(f"\n=============================================")
    print(f"Búsqueda: '{query}'")
    print(f"=============================================")
    
    ret_docs = [] # Lista donde guardaremos los resultados limpios para devolverlos
    
    # Usamos zip() para iterar los 3 arrays al mismo tiempo, empatando doc, meta y dist en el mismo índice
    for doc, meta, dist in zip(documentos, metadatos, distancias):
        # La distancia devuelta suele ser "Squared L2". Invertimos la lógica para tener un "Score de Similitud".
        # Ecuación: 1.0 / (1.0 + distancia) -> Cuanto menor la distancia, el score se acerca más a 1.0 (100% de coincidencia)
        score = 1.0 / (1.0 + dist)
        
        # Agregamos el resultado empaquetado como diccionario a nuestra lista de retorno
        ret_docs.append({
            "titulo": meta['titulo'],
            "contenido": doc,
            "score": score
        })
        
        # Imprimimos en consola para visualización rápida al correr el script manualmente
        print(f"-> {meta['titulo']} (Score: {score:.4f})")
        print(f"  {doc}\n")
        
    return ret_docs # Devolvemos la lista de diccionarios final

# Bloque de ejecución principal para depurar/probar el código manualmente
if __name__ == "__main__":
    # Definimos 4 queries de prueba extraídas textualmente del README
    queries = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje"
    ]
    
    # Invocamos la función de búsqueda para cada query devolviendo los 2 mejores resultados
    for q in queries:
        buscar(q, n_resultados=2)
