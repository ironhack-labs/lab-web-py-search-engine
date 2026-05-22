import chromadb
from sentence_transformers import SentenceTransformer

modelo = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(path="./chroma_db")

#en indexar era create collection para crear la colección, aquí solo es para listarla, por eso get
coleccion = chroma_client.get_collection( 
    name="articulos"
)

def buscar(query, n_resultados=3):
    embedding_query = modelo.encode(query).tolist()
    resultados = coleccion.query(
        query_embeddings=[embedding_query],
        n_results=n_resultados
    )
    return resultados

# resultados = buscar("diferencias entre frameworks de frontend")

queries = [
    "¿cómo hacer una API en Python?",
    "diferencias entre frameworks de frontend",
    "cómo funciona la autenticación en aplicaciones web",
    "herramientas para trabajar con modelos de lenguaje"
]
for query in queries:
    print("\nQUERY:", query)

    resultados = buscar(query)

    for i in range(len(resultados["ids"][0])):
        print("Título:", resultados["metadatas"][0][i]["titulo"])
        print("Distancia:", resultados["distances"][0][i])
        print("---")