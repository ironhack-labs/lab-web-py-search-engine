import json

notebook_content = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 📊 Análisis del Motor de Búsqueda Semántica\n",
    "En este Notebook analizaremos el rendimiento de nuestro buscador vectorial local en ChromaDB, comparando las consultas clave y visualizando la relación de similitud entre los artículos del dataset."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# 1. Importar librerías necesarias\n",
    "import chromadb\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from buscar import buscar"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 📈 Parte 3: Tabla Comparativa de Resultados\n",
    "Ejecutamos las queries de prueba del enunciado y guardamos el mejor resultado encontrado para cada una junto a su score matemático."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "queries_prueba = [\n",
    "    \"¿cómo hacer una API en Python?\",\n",
    "    \"diferencias entre frameworks de frontend\",\n",
    "    \"cómo funciona la autenticación en aplicaciones web\",\n",
    "    \"herramientas para trabajar con modelos de lenguaje\"\n",
    "]\n",
    "\n",
    "datos_tabla = []\n",
    "\n",
    "for q in queries_prueba:\n",
    "    resultados = buscar(q, n_resultados=1) # Nos quedamos con el mejor\n",
    "    if resultados:\n",
    "        mejor = resultados[0]\n",
    "        datos_tabla.append({\n",
    "            \"Query\": q,\n",
    "            \"Mejor Resultado (Título)\": mejor[\"titulo\"],\n",
    "            \"Score Similitud\": mejor[\"score\"]\n",
    "        })\n",
    "\n",
    "df_comparativo = pd.DataFrame(datos_tabla)\n",
    "df_comparativo"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 🌡️ BONUS: Mapa de Calor de Similitud entre Artículos\n",
    "Vamos a extraer todos los artículos almacenados en ChromaDB y cruzaremos sus contenidos para ver cuáles se parecen más entre sí semánticamente."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Conectar a ChromaDB y extraer todos los documentos\n",
    "client = chromadb.PersistentClient(path=\"./database\")\n",
    "collection = client.get_collection(name=\"articulos_tech\")\n",
    "todo = collection.get(include=[\"documents\", \"metadatas\"])\n",
    "\n",
    "documentos = todo[\"documents\"]\n",
    "titulos = [m[\"titulo\"] for m in todo[\"metadatas\"]]\n",
    "num_articulos = len(documentos)\n",
    "\n",
    "# Construir la matriz de similitud cruzando todos los artículos\n",
    "matriz_similitud = np.zeros((num_articulos, num_articulos))\n",
    "\n",
    "for i in range(num_articulos):\n",
    "    # Buscamos el documento 'i' contra toda la colección\n",
    "    res = collection.query(query_texts=[documentos[i]], n_results=num_articulos)\n",
    "    \n",
    "    # Mapeamos los scores devueltos a sus posiciones originales correspondientes\n",
    "    for doc_idx, doc_id in enumerate(res[\"ids\"][0]):\n",
    "        original_pos = todo[\"ids\"].index(doc_id)\n",
    "        distancia = res[\"distances\"][0][doc_idx]\n",
    "        matriz_similitud[i][original_pos] = round(1 - distancia, 4)\n",
    "\n",
    "# Dibujar el Mapa de Calor\n",
    "plt.figure(figsize=(10, 8))\n",
    "sns.heatmap(\n",
    "    matriz_similitud, \n",
    "    annot=True, \n",
    "    cmap=\"coolwarm\", \n",
    "    xticklabels=titulos, \n",
    "    yticklabels=titulos,\n",
    "    vmin=0, vmax=1\n",
    ")\n",
    "plt.title(\"Mapa de Calor: Similitud Semántica entre Artículos\")\n",
    "plt.xticks(rotation=45, ha=\"right\")\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

with open("analisis.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook_content, f, indent=1, ensure_ascii=False)

print("✅ Archivo 'analisis.ipynb' generado con éxito.")