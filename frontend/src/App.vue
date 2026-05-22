<script setup>
import { ref } from 'vue'

const query = ref('')
const results = ref([])
const loading = ref(false)
const hasSearched = ref(false)
const error = ref(null)

const API_URL = 'http://localhost:8000/buscar'

const handleSearch = async () => {
  if (!query.value.trim()) return
  
  loading.value = true
  error.value = null
  hasSearched.value = true
  results.value = []
  
  try {
    const response = await fetch(`${API_URL}?q=${encodeURIComponent(query.value)}`)
    if (!response.ok) throw new Error(`ERROR RED UAC: ${response.status}`)
    const data = await response.json()
    results.value = data.resultados || []
  } catch (err) {
    console.error(err)
    error.value = "ERROR CRÍTICO: FALLO DE CONEXIÓN CON LA BASE DE DATOS PHOBOS."
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div>
    <!-- Header DOOM Style -->
    <h1 class="title">UAC TERMINAL</h1>
    
    <!-- Alertas -->
    <div v-if="error" class="result-card" style="border-color: var(--doom-red); margin: 2rem;">
      <p style="color: var(--doom-red); text-align: center; font-size: 2.2rem;">{{ error }}</p>
    </div>

    <!-- Animación parpadeante -->
    <div v-else-if="loading" class="loading">
      > ESCANEANDO SECTOR...
    </div>

    <div v-else-if="hasSearched && results.length === 0" class="no-results">
      > SIN INTELIGENCIA DISPONIBLE.
    </div>

    <!-- Lista de tarjetas de terminal -->
    <div v-else class="results-list">
      <div v-for="(res, index) in results" :key="index" class="result-card">
        <div class="result-header">
          <h2 class="result-title">{{ res.titulo }}</h2>
          <!-- En lugar de "Match", usamos la abreviación clásica de armadura (ARM) del hud -->
          <span class="result-score">ARM {{ (res.score * 100).toFixed(0) }}%</span>
        </div>
        <p class="result-content">{{ res.contenido }}</p>
      </div>
    </div>

    <!-- HUD Inferior Original DOOM -->
    <div class="hud-container">
      <form class="hud-inner" @submit.prevent="handleSearch">
        <input 
          v-model="query" 
          type="text" 
          class="search-input" 
          placeholder="> INTRODUCE COMANDO DE BÚSQUEDA..."
          :disabled="loading"
          autofocus
        />
        <button type="submit" class="search-button" :disabled="loading || !query.trim()">
          {{ loading ? '...' : 'FIRE' }}
        </button>
      </form>
    </div>
  </div>
</template>

<style src="./style.css"></style>
