<script setup>
// Importamos 'ref' de vue. 'ref' sirve para crear variables "reactivas".
// Cuando una variable reactiva cambia, Vue automáticamente redibuja en pantalla los pedazos de interfaz afectados.
import { ref } from 'vue'

// --- ESTADO LOCAL (Variables de la interfaz) ---
const query = ref('') // Guarda exactamente lo que el usuario está escribiendo en el cuadro de búsqueda
const results = ref([]) // Un array (lista) que almacenará las tarjetas de resultados provenientes de FastAPI
const loading = ref(false) // Interruptor booleano. Verdadero mientras esperamos la respuesta de la API (para mostrar el spinner)
const hasSearched = ref(false) // Indica si el usuario ya pulsó "Buscar" al menos una vez (para mostrar "No hay resultados" correctamente)
const error = ref(null) // Guarda el mensaje de texto de un error si algo sale mal con la red o el servidor

// Guardamos la URL local de nuestra API de Python (FastAPI). Por defecto corre en el puerto 8000.
const API_URL = 'http://localhost:8000/buscar'

// Función asíncrona que se invoca en el evento "submit" del formulario (cuando se pulsa Enter o clic en Buscar)
const handleSearch = async () => {
  // Si el usuario intentó buscar un cuadro vacío o puros espacios, cancelamos y no hacemos nada
  if (!query.value.trim()) return
  
  // Reiniciamos el entorno de búsqueda
  loading.value = true // Activa visualmente el mensaje de "Analizando semántica..."
  error.value = null // Borramos cualquier mensaje de error de un intento anterior
  hasSearched.value = true // Marcamos internamente que hemos comenzado un proceso de búsqueda
  results.value = [] // Vaciamos los resultados antiguos de la pantalla
  
  try {
    // Realizamos la llamada de red a la API (FastAPI) usando la función fetch nativa de JavaScript
    // 'encodeURIComponent' se asegura de que si el usuario buscó caracteres raros (espacios, ?, &) no se rompa la URL
    const response = await fetch(`${API_URL}?q=${encodeURIComponent(query.value)}`)
    
    // Si la respuesta del servidor es distinta al código "200 OK", disparamos un error intencionalmente
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`)
    }
    
    // Convertimos la respuesta binaria del servidor a un objeto Javascript (JSON)
    const data = await response.json()
    
    // Si en el JSON devuelto existe un atributo "resultados"
    if (data.resultados) {
      // Sustituimos nuestra variable local 'results' por los datos de la API.
      // ¡Magia! Vue redibujará las "cards" en pantalla de forma instantánea.
      results.value = data.resultados 
    } else {
      results.value = [] // Medida de seguridad por si FastAPI responde un objeto extraño
    }
  } catch (err) {
    // Si el servidor de Python está apagado, si hay errores de CORS, o si se pierde la conexión a Internet, cae aquí.
    console.error(err) // Mostramos el log crudo en la consola F12 de Chrome para depurar
    error.value = "Error de Conexión. Asegúrate de que FastAPI (uvicorn app:app) está corriendo en tu terminal."
  } finally {
    // El bloque finally SIEMPRE se ejecuta al final, haya ido bien o haya fallado.
    loading.value = false // Apagamos el aviso de carga y rehabilitamos el botón de buscar
  }
}
</script>

<template>
  <!-- Contenedor principal estilizado con efecto visual 'Glassmorphism' en style.css -->
  <div class="glass-panel">
    
    <!-- Título superior -->
    <h1 class="title">Buscador Semántico</h1>
    
    <!-- Formulario HTML. El '@submit.prevent' bloquea el recargo tradicional de la página al dar enter
         y en su lugar delega el trabajo a la función JavaScript 'handleSearch' -->
    <form class="search-container" @submit.prevent="handleSearch">
      
      <!-- 'v-model' crea un enlace bidireccional. Lo que se escriba aquí actualiza la variable 'query' -->
      <!-- ':disabled' congela la barra si la app está cargando -->
      <input 
        v-model="query" 
        type="text" 
        class="search-input" 
        placeholder="¿Qué quieres aprender hoy? (ej. Python, APIs, React...)"
        :disabled="loading"
        autofocus
      />
      
      <!-- Botón de ejecución. Queda desactivado si está cargando o si el input de texto está totalmente vacío -->
      <button type="submit" class="search-button" :disabled="loading || !query.trim()">
        <!-- Operador ternario: si 'loading' es true pinta un texto, sino pinta el otro -->
        {{ loading ? 'Buscando...' : 'Buscar' }}
      </button>
    </form>

    <!-- RENDERIZADO CONDICIONAL DE VUE (v-if / v-else-if / v-else) -->
    
    <!-- Condición 1: Ocurrió un error de red -->
    <div v-if="error" class="result-card" style="border-color: rgba(239, 68, 68, 0.5);">
      <p style="color: #ef4444; text-align: center;">{{ error }}</p>
    </div>

    <!-- Condición 2: Estamos esperando respuesta del backend -->
    <div v-else-if="loading" class="loading">
      Analizando similitud vectorial con IA...
    </div>

    <!-- Condición 3: El backend respondió, pero no nos envió ninguna carta (array vacío) -->
    <div v-else-if="hasSearched && results.length === 0" class="no-results">
      No hay ninguna coincidencia en la base de datos de artículos.
    </div>

    <!-- Condición 4 (Definitiva): El backend nos devolvió un array exitoso de artículos -->
    <div v-else class="results-list">
      
      <!-- 'v-for' es un bucle for-loop en HTML. Repetirá este bloque <div> por cada elemento en el array 'results' -->
      <!-- ':key' ayuda a Vue a identificar elementos de forma eficiente. Usamos el 'index' del array -->
      <div 
        v-for="(res, index) in results" 
        :key="index" 
        class="result-card"
        :style="{ animationDelay: `${index * 0.1}s` }" 
      >
        <!-- Inyección del retraso CSS en línea para lograr el efecto escalonado al aparecer tarjetas -->

        <div class="result-header">
          <!-- Inyectamos el título que nos envió la IA usando dobles llaves -->
          <h2 class="result-title">{{ res.titulo }}</h2>
          <!-- Multiplicamos el score flotante x 100 y le pedimos 1 decimal para renderizarlo como porcentaje (ej. 45.9%) -->
          <span class="result-score">{{ (res.score * 100).toFixed(1) }}% Match</span>
        </div>
        
        <!-- Contenido principal del artículo extraído de ChromaDB -->
        <p class="result-content">{{ res.contenido }}</p>
      </div>

    </div>
  </div>
</template>

<!-- Cargamos nuestros estilos CSS ubicados en la misma carpeta para aplicarlos globalmente -->
<style src="./style.css"></style>
