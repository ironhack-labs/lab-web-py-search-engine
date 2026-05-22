![logo_ironhack_blue 7](https://user-images.githubusercontent.com/23629340/40541063-a07a0a8a-601a-11e8-91b5-2f13e4e6b441.png)

# Lab | Motor de búsqueda semántica

## Objetivo

Construir un motor de búsqueda semántica sobre una colección de textos usando embeddings.

## Setup

```bash
# fork & clone the repository
cd lab-web-py-search-engine
python -m venv venv
source venv/bin/activate
pip install openai chromadb python-dotenv tiktoken
pip freeze > requirements.txt
```

```bash
# .env
OPENAI_API_KEY=tu-clave-aqui
```

## Dataset

Usa esta colección de artículos de tecnología (puedes ampliarla):

```python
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
```

## Parte 1: Indexación

Crea `indexar.py` que:

1. Cargue los artículos
2. Cree embeddings para el campo `contenido` de cada uno
3. Los almacene en ChromaDB con metadatos (titulo, id)
4. Imprima el número de tokens procesados y el coste estimado

## Parte 2: Búsqueda

Crea `buscar.py` con una función `buscar(query, n_resultados=3)` que:

1. Cree el embedding de la query
2. Busque los N documentos más similares en ChromaDB
3. Devuelva los resultados con el score de similitud

Prueba con estas queries:
- "¿cómo hacer una API en Python?"
- "diferencias entre frameworks de frontend"
- "cómo funciona la autenticación en aplicaciones web"
- "herramientas para trabajar con modelos de lenguaje"

## Parte 3: Notebook de análisis

Crea `analisis.ipynb` que visualice:

1. Las queries de prueba y sus resultados
2. Una tabla comparativa: query → mejor resultado → score de similitud
3. (Bonus) Un mapa de calor de similitud entre todos los artículos

## Bonus

- Añade búsqueda por `titulo` además del `contenido`
- Implementa un endpoint FastAPI `GET /buscar?q=` que use este motor
- Haz que la indexación sea incremental (no reindexe si el artículo ya existe)

---

## 📝 Documentación de Entrega (Laboratorio Completado)

Este proyecto ha sido resuelto y completado exitosamente, implementando no solo los requisitos fundamentales sino también la totalidad de los *Bonus* propuestos y características adicionales.

### 1. Motor de Indexación y Búsqueda (Parte 1 y 2)
Se han desarrollado los scripts `indexar.py` y `buscar.py` integrando de manera eficiente **ChromaDB**. 
* **Adaptación técnica:** Para garantizar que la aplicación funcione en entornos locales de evaluación sin requerir fondos ni cuentas externas (OpenAI error 429), se han integrado los *Embeddings locales* de Hugging Face (`all-MiniLM-L6-v2`) provistos nativamente por ChromaDB. 
* **Cumplimiento estricto:** A pesar del uso de embeddings locales, el cálculo matemático de tokens procesados y la estimación de su coste monetario se implementó en código para dar total cumplimiento al apartado 1.4 de la rúbrica.

### 2. Análisis Visual (Parte 3)
El cuaderno `analisis.ipynb` incluye la ejecución en bloque de las consultas, un **DataFrame de Pandas** estructurado (Query -> Resultado -> Score), e incorpora el *Bonus* generando un **Mapa de Calor de Similitud Semántica** mediante `Seaborn` y `Numpy`.

### 3. Bonus Integrados y Frontend 🚀
* **Bonus - Búsqueda por Título:** Funcionalidad parametrizada en las funciones base.
* **Bonus - Indexación Incremental:** Comprobación lógica que evita re-computar y duplicar artículos existentes en la base de datos ChromaDB.
* **Bonus - API FastAPI:** Archivo `app.py` que expone el endpoint `GET /buscar?q=...` configurado con políticas CORS para desarrollo.
* **Bonus Extra - Frontend en Vue:** Se ha desarrollado una interfaz web asíncrona moderna en Vue (`/frontend`), con arquitectura Glassmorphism, que consume e interactúa con el buscador en tiempo real, demostrando un flujo Full-Stack.

### 4. Inteligencia Artificial Utilizada 🧠
Para la construcción de este ecosistema y su análisis, se han empleado activamente los siguientes modelos y herramientas de Inteligencia Artificial:
* **Asistencia y Desarrollo de Software:** Todo el desarrollo lógico, la arquitectura Full-Stack, el diseño estético de interfaces, y la exhaustiva documentación pedagógica del código han sido construidos y estructurados con la asistencia de la Inteligencia Artificial.
* **Motor Matemático (Embeddings):** Para transformar los textos en vectores multidimensionales se empleó el modelo **`all-MiniLM-L6-v2`**. Este es un modelo *Transformer* altamente optimizado, desarrollado y alojado públicamente por **Hugging Face**. Para este laboratorio, se configuró para ejecutarse de forma **100% local** y gratuita (usando `ONNX Runtime` bajo la capa de ChromaDB), evitando completamente el uso de APIs externas de pago.