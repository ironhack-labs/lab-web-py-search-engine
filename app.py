from fastapi import FastAPI, Query # Importamos FastAPI para el backend web y Query para validar parámetros de URL
from fastapi.middleware.cors import CORSMiddleware # Importamos middleware para habilitar acceso de orígenes externos
from buscar import buscar # Importamos nuestra función de búsqueda ya programada y comentada

# Inicializamos la aplicación FastAPI. Los títulos aparecen en la documentación Swagger generada automáticamente
app = FastAPI(title="Motor de Búsqueda Semántica API", description="Bonus: API con FastAPI para buscar artículos mediante embeddings")

# Añadimos el "middleware" CORS (Cross-Origin Resource Sharing) a la aplicación.
# Esto es vital porque el frontend de Vue corre en un puerto distinto (5173) al de la API (8000).
# Los navegadores web bloquean peticiones entre puertos distintos por seguridad a menos que tengan este permiso.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite que CUALQUIER origen haga peticiones (sólo ideal para desarrollo, no para producción)
    allow_credentials=True,
    allow_methods=["*"], # Permite cualquier método HTTP (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"], # Permite cualquier encabezado de red HTTP en la petición
)

# Endpoint principal ("raíz"). Cuando alguien visite "http://localhost:8000/" devolverá este mensaje
@app.get("/")
def home():
    # Retorna un diccionario que FastAPI convierte en formato JSON automáticamente
    return {"mensaje": "Bienvenido a la API del Motor de Búsqueda Semántica. Ve a /docs para probarla."}

# Endpoint de búsqueda (Parte del Bonus). Responde a peticiones GET en "/buscar"
@app.get("/buscar")
def endpoint_buscar(
    # Parámetro 'q': es el texto obligatorio que el usuario buscará (ej: /buscar?q=Python)
    q: str = Query(..., description="La query a buscar"), 
    # Parámetro 'n': número máximo de resultados (opcional, por defecto 3)
    n: int = Query(3, description="Número de resultados"),
    # Parámetro 'titulo': filtro opcional para acotar la búsqueda exclusivamente en los títulos
    titulo: str = Query(None, description="Filtrar por título")
):
    try:
        # Llamamos a nuestra función de búsqueda importada del script buscar.py
        resultados = buscar(q, n_resultados=n, titulo_contiene=titulo)
        
        # Devolvemos un JSON que contiene tanto la consulta original como la lista de documentos
        return {"query": q, "resultados": resultados}
    except Exception as e:
        # En caso de que el motor de IA local falle o la base de datos no esté inicializada,
        # atrapamos el error para que la API no devuelva 500 Interno sin explicación.
        return {"error": str(e)}

# Para ejecutar este servidor localmente se utiliza el comando desde consola: uvicorn app:app --reload
