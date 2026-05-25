import os
from dotenv import load_dotenv
from openai import OpenAI
import chromadb

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODELO_EMBEDDING = "text-embedding-3-small"

chroma_client = chromadb.PersistentClient(path="chroma_db")

coleccion = chroma_client.get_or_create_collection(
    name="articulos",
    metadata={"hnsw:space": "cosine"}
)


def crear_embedding(texto):
    respuesta = client.embeddings.create(
        model=MODELO_EMBEDDING,
        input=texto
    )

    return respuesta.data[0].embedding


def buscar(query, n_resultados=3):
    embedding_query = crear_embedding(query)

    resultados = coleccion.query(
        query_embeddings=[embedding_query],
        n_results=n_resultados
    )

    lista_resultados = []

    for i in range(len(resultados["ids"][0])):
        distancia = resultados["distances"][0][i]
        score_similitud = 1 - distancia

        resultado = {
            "id": resultados["ids"][0][i],
        "titulo": resultados["metadatas"][0][i]["titulo"],
        "contenido": resultados["documents"][0][i],
        "distancia": distancia,
        "score_similitud": score_similitud
        }

        lista_resultados.append(resultado)

    return lista_resultados


if __name__ == "__main__":
    queries = [
        "¿cómo hacer una API en Python?",
        "diferencias entre frameworks de frontend",
        "cómo funciona la autenticación en aplicaciones web",
        "herramientas para trabajar con modelos de lenguaje"
    ]

    for query in queries:
        print("\n" + "=" * 80)
        print(f"QUERY: {query}")
        print("=" * 80)

        resultados = buscar(query)

        for resultado in resultados:
            
            print(f"Título: {resultado['titulo']}")
            print(f"Distancia: {resultado['distancia']}")
            print(f"Score de similitud: {resultado['score_similitud']}")
            print(f"Contenido: {resultado['contenido']}")
            print("-" * 40)