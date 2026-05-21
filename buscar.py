import ollama
import chromadb

MODELO_EMBEDDING = "nomic-embed-text"

chroma_client = chromadb.PersistentClient(path="./chroma_db")
coleccion = chroma_client.get_collection("articulos")


def buscar(query: str, n_resultados: int = 3) -> list[dict]:
    respuesta = ollama.embeddings(model=MODELO_EMBEDDING, prompt=query)
    vector_query = respuesta["embedding"]

    resultados = coleccion.query(
        query_embeddings=[vector_query],
        n_results=n_resultados,
        include=["documents", "metadatas", "distances"],
    )

    items = []
    for i in range(len(resultados["ids"][0])):
        distancia = resultados["distances"][0][i]
        similitud = 1 - distancia  # distancia coseno → similitud
        items.append({
            "id": resultados["ids"][0][i],
            "titulo": resultados["metadatas"][0][i]["titulo"],
            "contenido": resultados["documents"][0][i],
            "similitud": round(similitud, 4),
        })
    return items


if __name__ == "__main__":
    queries = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje",
    ]

    for query in queries:
        print(f"\nQuery: {query}")
        print("-" * 60)
        resultados = buscar(query, n_resultados=3)
        for r in resultados:
            print(f"  [{r['similitud']:.4f}] {r['titulo']}")
            print(f"           {r['contenido'][:80]}...")
