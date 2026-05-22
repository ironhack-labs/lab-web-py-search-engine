import os # Proporciona funciones para interactuar con el sistema operativo
import chromadb # Importamos ChromaDB, que es la base de datos vectorial que usaremos
from chromadb.utils import embedding_functions # Importamos las funciones para generar embeddings locales

# Lista estática de artículos de ejemplo ("dataset")
articulos = [
    {"id": "1", "titulo": "FastAPI vs Flask", "contenido": "FastAPI ofrece validación automática con Pydantic, documentación Swagger integrada y mejor rendimiento asíncrono que Flask."},
    {"id": "2", "titulo": "React vs Vue", "contenido": "React tiene un ecosistema más grande y es mantenido por Meta. Vue tiene una curva de aprendizaje más suave y una sintaxis más intuitiva."},
    {"id": "3", "titulo": "PostgreSQL para principiantes", "contenido": "PostgreSQL es una base de datos relacional open source con soporte para JSON, búsqueda de texto completo y extensiones como pgvector."},
    {"id": "4", "titulo": "Introducción a los LLMs", "contenido": "Los Large Language Models son redes neuronales entrenadas para predecir la siguiente palabra. GPT-4, Claude y Gemini son ejemplos populares."},
    {"id": "5", "titulo": "Despliegue con Docker", "contenido": "Docker permite empaquetar aplicaciones en contenedores que se ejecutan de forma consistente en cualquier entorno."},
    {"id": "6", "titulo": "Autenticación JWT", "contenido": "JSON Web Tokens permiten transmitir información verificada entre partes. Se usan para autenticación stateless en APIs REST."},
    {"id": "7", "titulo": "LangChain para agentes", "contenido": "LangChain simplifica la construcción de aplicaciones con LLMs, proporcionando abstracciones para cadenas, agentes y memoria."},
    {"id": "8", "titulo": "Python vs JavaScript para IA", "contenido": "Python domina el ecosistema de IA gracias a librerías como NumPy, PyTorch y HuggingFace. JavaScript tiene opciones como TensorFlow.js pero es menos maduro."},
]

def indexar():
    # Función principal encargada de cargar los datos y guardarlos (indexarlos) en la BD
    print("Iniciando indexación local...")
    
    # Inicializamos el cliente de Chroma indicando la ruta local donde guardará los archivos físicos
    chroma_client = chromadb.PersistentClient(path="./chroma_data")
    
    # Definimos la función generadora de embeddings (transforma texto a números)
    # Por defecto usa un modelo local gratuito (all-MiniLM-L6-v2 de Hugging Face)
    local_ef = embedding_functions.DefaultEmbeddingFunction()
    
    # Obtenemos o creamos una "colección" (el equivalente a una tabla en bases de datos relacionales)
    coleccion = chroma_client.get_or_create_collection(
        name="articulos_tech", # Nombre de la colección
        embedding_function=local_ef # Le asignamos nuestro generador de embeddings local
    )
    
    # Obtenemos los IDs de los artículos que ya están guardados en la BD
    existentes = coleccion.get()['ids']
    
    # Filtramos la lista original para quedarnos SOLO con los artículos que NO están en la BD (Indexación incremental)
    articulos_a_indexar = [art for art in articulos if art["id"] not in existentes]
    
    # Si la lista filtrada está vacía, significa que no hay nada nuevo que hacer
    if not articulos_a_indexar:
        print("Todos los artículos ya están indexados. Terminando...")
        return # Salimos de la función prematuramente
        
    print(f"Nuevos artículos a indexar: {len(articulos_a_indexar)}")
    
    # Cálculo simulado de tokens para cumplir estrictamente con el paso 4 del README.
    # Se simula asumiendo matemáticamente que 1 token equivale a ~4 caracteres
    total_caracteres = sum(len(art["contenido"]) for art in articulos_a_indexar)
    tokens_estimados = total_caracteres // 4 # División entera
    # El costo estimado asume que la API cobraría 0.02 dólares por cada millón de tokens
    costo_estimado = (tokens_estimados / 1000000) * 0.02 
    
    # Imprimimos los resultados del cálculo
    print(f"Total de tokens procesados (estimado): {tokens_estimados}")
    print(f"Costo estimado de indexación: ${costo_estimado:.6f} USD")
    
    # Preparamos 3 listas vacías para alimentar a ChromaDB
    ids = [] # Guardará los identificadores únicos
    metadatos = [] # Guardará diccionarios con información extra (ej. el título)
    documentos = [] # Guardará el texto principal (el contenido)
    
    # Recorremos cada artículo nuevo para separarlo en las listas
    for art in articulos_a_indexar:
        print(f"Procesando: {art['titulo']}")
        ids.append(art["id"]) # Extraemos el id
        metadatos.append({"titulo": art["titulo"]}) # Guardamos el título como metadato para poder buscar por él después
        documentos.append(art["contenido"]) # Extraemos el contenido
        
    print("Generando embeddings locales y guardando en base de datos (puede tardar un momento la primera vez)...")
    
    # Insertamos todos los datos estructurados en la colección de ChromaDB de golpe
    # ChromaDB ejecutará "local_ef" por detrás para calcular los vectores automáticamente
    coleccion.add(
        ids=ids,
        metadatas=metadatos,
        documents=documentos
    )
    
    print("Indexación completada con éxito.")

# Este bloque asegura que la función indexar() solo se corra si ejecutamos este archivo directamente
if __name__ == "__main__":
    indexar()
