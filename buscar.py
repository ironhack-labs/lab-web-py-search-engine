from sentence_transformers import SentenceTransformer
import chromadb

# ── Cargar modelo y base de datos ─────────────────────────────────
modelo = SentenceTransformer("all-MiniLM-L6-v2")
cliente_chroma = chromadb.PersistentClient(path="./chroma_db")
coleccion = cliente_chroma.get_collection("articulos")

# ── Función de búsqueda ───────────────────────────────────────────
def buscar(query, n_resultados=3):
    embedding_query = modelo.encode(query).tolist()
    
    resultados = coleccion.query(
        query_embeddings=[embedding_query],
        n_results=n_resultados,
    )
    
    salida = []
    for i in range(len(resultados["ids"][0])):
        salida.append({
            "id":        resultados["ids"][0][i],
            "titulo":    resultados["metadatas"][0][i]["titulo"],
            "contenido": resultados["documents"][0][i],
            "distancia": round(resultados["distances"][0][i], 4),
        })
    return salida

# ── Pruebas ───────────────────────────────────────────────────────
queries = [
    "¿cómo hacer una API en Python?",
    "diferencias entre frameworks de frontend",
    "cómo funciona la autenticación en aplicaciones web",
    "herramientas para trabajar con modelos de lenguaje",
]

for query in queries:
    print(f"\n🔍 Query: {query}")
    print("-" * 60)
    resultados = buscar(query)
    for r in resultados:
        print(f"  [{r['distancia']}] {r['titulo']}")
        print(f"           {r['contenido'][:80]}...")