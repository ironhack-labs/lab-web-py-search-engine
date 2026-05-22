from fastapi import FastAPI, Query
import chromadb
from groq import Groq
import os
from dotenv import load_dotenv
from buscar import buscar

load_dotenv()

app = FastAPI(
    title="Motor de Búsqueda Semántica con IA (Groq)",
    description="API que busca artículos en ChromaDB y usa Groq para redactar la respuesta.",
    version="1.1.0"
)

# Inicializar los clientes de Chroma y Groq
client = chromadb.PersistentClient(path="./database")
collection = client.get_collection(name="articulos_tech")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.get("/buscar")
def api_buscar(q: str = Query(..., description="Frase a buscar semánticamente")):
    # 1. Recuperamos los artículos más relevantes de ChromaDB
    resultados_contenido = buscar(q, n_resultados=2)
    
    if not resultados_contenido:
        return {"query": q, "respuesta_ia": "No encontré información relevante en la base de datos."}
    
    # 2. Juntamos los textos encontrados para dárselos como contexto a Groq
    contexto_articulos = "\n\n".join([
        f"Título: {res['titulo']}\nContenido: {res['contenido']}" 
        for res in resultados_contenido
    ])
    
    # 3. Diseñamos el prompt para Groq (Sistema RAG)
    prompt_sistema = (
        "Eres un asistente técnico experto. Tu tarea es responder a la duda del usuario "
        "utilizando única y exclusivamente el contexto de los artículos provistos. "
        "Si el contexto no contiene la respuesta, di amablemente que no dispones de esa información."
    )
    
    prompt_usuario = f"Contexto disponible:\n{contexto_articulos}\n\nPregunta del usuario: {q}"
    
    # 4. Llamamos a Groq para que genere la respuesta
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": prompt_usuario}
        ],
        model="llama-3.1-8b-instant",
        temperature=0.2
    )
    
    respuesta_final = chat_completion.choices[0].message.content
    
    # Devolvemos tanto los artículos fuente como la respuesta redactada por la IA
    return {
        "query": q,
        "respuesta_ia": respuesta_final,
        "fuentes_utilizadas": resultados_contenido
    }