import chromadb
from sentence_transformers import SentenceTransformer

modelo = SentenceTransformer("all-MiniLM-L6-v2")

def buscar(query, n_resultados=3):
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_collection(name="articulos")

    query_embedding = modelo.encode([query]).tolist()

    resultados = collection.query(
        query_embeddings=query_embedding,
        n_results=n_resultados,
        include=["documents", "metadatas", "distances"]
    )

    docs = resultados["documents"][0]
    metadatas = resultados["metadatas"][0]
    distances = resultados["distances"][0]

    salida = []
    for doc, meta, dist in zip(docs, metadatas, distances):
        salida.append({
            "id": meta["id"],
            "titulo": meta["titulo"],
            "contenido": doc,
            "score": round(1 - dist, 4)
        })
    return salida


if __name__ == "__main__":
    queries = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje",
    ]

    for q in queries:
        print(f"\n--- Query: {q} ---")
        for r in buscar(q):
            print(f"  [{r['score']:.4f}] {r['titulo']}")
            print(f"         {r['contenido'][:80]}...")
