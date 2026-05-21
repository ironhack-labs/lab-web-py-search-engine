import chromadb
from sentence_transformers import SentenceTransformer
from datos import articulos

modelo = SentenceTransformer("all-MiniLM-L6-v2")

def indexar():
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name="articulos")

    ids_existentes = set()
    try:
        ids_existentes = set(collection.get()["ids"])
    except Exception:
        pass

    docs_nuevos = [a for a in articulos if a["id"] not in ids_existentes]

    if not docs_nuevos:
        print("No hay artículos nuevos que indexar.")
        return

    textos = [a["contenido"] for a in docs_nuevos]
    ids = [a["id"] for a in docs_nuevos]
    metadatos = [{"titulo": a["titulo"], "id": a["id"]} for a in docs_nuevos]

    embeddings = modelo.encode(textos, show_progress_bar=True).tolist()

    collection.add(
        documents=textos,
        embeddings=embeddings,
        metadatas=metadatos,
        ids=ids
    )

    print(f"Indexados {len(docs_nuevos)} artículos correctamente.")

if __name__ == "__main__":
    indexar()
