from fastapi import FastAPI, Query
from buscar import buscar

app = FastAPI(title="Motor de Búsqueda Semántica")

@app.get("/buscar")
def buscar_endpoint(q: str = Query(..., description="Consulta de búsqueda"), n: int = Query(3, description="Número de resultados")):
    resultados = buscar(q, n_resultados=n)
    return {"query": q, "resultados": resultados}
