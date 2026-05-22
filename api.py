import os
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from buscar import buscar

app = FastAPI(
    title="Motor de Búsqueda Semántica",
    description="API y cliente para búsqueda semántica con ChromaDB",
    version="1.0.0"
)

# Servir una interfaz web hermosa y premium en el endpoint raíz
@app.get("/", response_class=HTMLResponse)
def index():
    html_content = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>KRONOS // Neural Search Engine</title>
        <!-- Google Fonts: Syne (Display) y Plus Jakarta Sans (Body) -->
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap" rel="stylesheet">
        
        <style>
            :root {
                --bg-deep: #020204;
                --bg-card: rgba(8, 12, 22, 0.65);
                --border-color: rgba(0, 255, 135, 0.15);
                --border-glow: rgba(0, 255, 135, 0.3);
                --accent-primary: #00ff87;
                --accent-secondary: #0bd3d3;
                --text-primary: #f8fafc;
                --text-secondary: #94a3b8;
                --text-muted: #475569;
                --font-display: 'Syne', sans-serif;
                --font-body: 'Plus Jakarta Sans', sans-serif;
            }

            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }

            body {
                background-color: var(--bg-deep);
                color: var(--text-primary);
                font-family: var(--font-body);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                padding: 3rem 1.5rem;
                overflow-x: hidden;
                position: relative;
            }

            /* Ambient Light Spheres (Organic Cyber-Glows) */
            .glow-sphere-1 {
                position: absolute;
                top: 10%;
                left: -10%;
                width: 50vw;
                height: 50vw;
                border-radius: 50%;
                background: radial-gradient(circle, rgba(0, 255, 135, 0.08) 0%, transparent 70%);
                filter: blur(80px);
                z-index: -1;
                animation: float-slow 20s infinite alternate;
            }

            .glow-sphere-2 {
                position: absolute;
                bottom: 10%;
                right: -10%;
                width: 45vw;
                height: 45vw;
                border-radius: 50%;
                background: radial-gradient(circle, rgba(11, 211, 211, 0.06) 0%, transparent 70%);
                filter: blur(80px);
                z-index: -1;
                animation: float-slow 25s infinite alternate-reverse;
            }

            /* Vector Grid Background overlay */
            .vector-grid {
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background-image: 
                    linear-gradient(rgba(255, 255, 255, 0.007) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255, 255, 255, 0.007) 1px, transparent 1px);
                background-size: 50px 50px;
                z-index: -2;
                pointer-events: none;
            }

            @keyframes float-slow {
                0% { transform: translate(0, 0) scale(1); }
                100% { transform: translate(8%, 10%) scale(1.15); }
            }

            .container {
                width: 100%;
                max-width: 960px;
                display: flex;
                flex-direction: column;
                gap: 2.5rem;
                z-index: 1;
            }

            /* Futuristic Header Design */
            header {
                display: flex;
                flex-direction: column;
                align-items: center;
                text-align: center;
                position: relative;
            }

            .brand-pre {
                font-size: 0.75rem;
                font-weight: 700;
                letter-spacing: 0.4em;
                color: var(--accent-primary);
                text-transform: uppercase;
                margin-bottom: 0.5rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
                animation: fade-in 1s ease;
            }

            .brand-pre::before, .brand-pre::after {
                content: '';
                display: inline-block;
                width: 6px;
                height: 6px;
                background-color: var(--accent-primary);
                transform: rotate(45deg);
            }

            h1 {
                font-family: var(--font-display);
                font-size: 3.5rem;
                font-weight: 800;
                letter-spacing: -0.03em;
                text-transform: uppercase;
                background: linear-gradient(90deg, #ffffff 30%, rgba(255, 255, 255, 0.3) 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                line-height: 1.1;
                margin-bottom: 0.75rem;
                animation: fade-in 1.2s cubic-bezier(0.16, 1, 0.3, 1);
            }

            p.subtitle {
                font-size: 1rem;
                color: var(--text-secondary);
                max-width: 500px;
                line-height: 1.6;
                font-weight: 300;
                animation: fade-in 1.4s ease;
            }

            /* System Status Drawer */
            .system-status {
                display: flex;
                justify-content: center;
                flex-wrap: wrap;
                gap: 1.5rem;
                margin-top: 1.5rem;
                font-size: 0.65rem;
                font-family: monospace;
                letter-spacing: 0.15em;
                color: var(--text-muted);
                text-transform: uppercase;
                animation: fade-in 1.6s ease;
            }

            .status-item {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                background: rgba(255, 255, 255, 0.02);
                padding: 0.3rem 0.7rem;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }

            .status-dot {
                width: 5px;
                height: 5px;
                border-radius: 50%;
                background-color: var(--accent-primary);
                box-shadow: 0 0 8px var(--accent-primary);
            }

            /* Search Interface Panel */
            .search-panel {
                background: var(--bg-card);
                backdrop-filter: blur(20px);
                -webkit-backdrop-filter: blur(20px);
                border: 1px solid var(--border-color);
                border-radius: 20px;
                padding: 2.2rem;
                box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
                position: relative;
                overflow: hidden;
                animation: panel-enter 0.8s cubic-bezier(0.16, 1, 0.3, 1);
            }

            .search-panel::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 2px;
                background: linear-gradient(90deg, transparent, var(--accent-primary), var(--accent-secondary), transparent);
            }

            .search-form {
                display: flex;
                gap: 1rem;
                width: 100%;
                position: relative;
            }

            .input-bracket {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                pointer-events: none;
                border-radius: 12px;
                transition: all 0.3s ease;
            }

            .search-input-container {
                position: relative;
                flex: 1;
            }

            input[type="text"] {
                width: 100%;
                padding: 1.2rem 1.5rem;
                background-color: rgba(2, 2, 4, 0.8);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                color: var(--text-primary);
                font-size: 1.05rem;
                font-family: var(--font-body);
                outline: none;
                transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
            }

            input[type="text"]:focus {
                border-color: var(--accent-primary);
                box-shadow: 0 0 25px rgba(0, 255, 135, 0.15);
                background-color: rgba(2, 2, 4, 0.95);
            }

            button {
                background: linear-gradient(135deg, var(--accent-primary) 0%, var(--accent-secondary) 100%);
                border: none;
                border-radius: 12px;
                color: #020204;
                font-family: var(--font-body);
                font-weight: 700;
                padding: 0 2.5rem;
                cursor: pointer;
                transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
                font-size: 0.95rem;
                text-transform: uppercase;
                letter-spacing: 0.1em;
                box-shadow: 0 4px 20px rgba(0, 255, 135, 0.25);
            }

            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 30px rgba(0, 255, 135, 0.45);
                opacity: 0.95;
            }

            button:active {
                transform: translateY(0);
            }

            /* Settings & Recommendations Drawer */
            .settings-row {
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 1.5rem;
                margin-top: 1.5rem;
                padding-top: 1.2rem;
                border-top: 1px solid rgba(255, 255, 255, 0.05);
                font-size: 0.8rem;
            }

            .limit-control {
                display: flex;
                align-items: center;
                gap: 0.75rem;
                color: var(--text-secondary);
                font-weight: 500;
            }

            select {
                background: rgba(2, 2, 4, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                color: var(--text-primary);
                padding: 0.35rem 0.75rem;
                outline: none;
                cursor: pointer;
                font-family: var(--font-body);
                transition: all 0.2s ease;
            }

            select:focus {
                border-color: var(--accent-primary);
            }

            .suggestions-container {
                display: flex;
                align-items: center;
                gap: 0.75rem;
            }

            .suggestions-label {
                color: var(--text-muted);
                font-weight: 600;
                font-size: 0.75rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .tags-wrapper {
                display: flex;
                flex-wrap: wrap;
                gap: 0.5rem;
            }

            .tag-bracket {
                cursor: pointer;
                font-size: 0.75rem;
                color: var(--text-secondary);
                background: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 8px;
                padding: 0.4rem 0.8rem;
                transition: all 0.25s ease;
                font-weight: 500;
            }

            .tag-bracket:hover {
                color: var(--accent-primary);
                background: rgba(0, 255, 135, 0.05);
                border-color: var(--accent-primary);
                transform: translateY(-1px);
            }

            /* Results Visual Section */
            .results-label {
                font-family: var(--font-display);
                font-size: 1.1rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: var(--text-primary);
                display: flex;
                align-items: center;
                gap: 0.75rem;
                margin-top: 1rem;
                opacity: 0;
                transition: opacity 0.5s ease;
            }

            .results-label.visible {
                opacity: 1;
            }

            .results-label::after {
                content: '';
                flex: 1;
                height: 1px;
                background: linear-gradient(90deg, rgba(255, 255, 255, 0.1) 0%, transparent 100%);
            }

            .results-list {
                display: flex;
                flex-direction: column;
                gap: 1.5rem;
            }

            /* Stunning Interactive Result Cards */
            .result-card {
                background: var(--bg-card);
                backdrop-filter: blur(15px);
                -webkit-backdrop-filter: blur(15px);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 16px;
                padding: 1.8rem;
                position: relative;
                overflow: hidden;
                display: flex;
                flex-direction: column;
                gap: 1.2rem;
                transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
                opacity: 0;
                transform: translateY(30px);
            }

            .result-card.animate-in {
                opacity: 1;
                transform: translateY(0);
            }

            .result-card:hover {
                transform: translateY(-5px);
                border-color: rgba(0, 255, 135, 0.3);
                box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5), 0 0 15px rgba(0, 255, 135, 0.05);
            }

            .result-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 3px;
                height: 0;
                background-color: var(--accent-primary);
                transition: height 0.4s cubic-bezier(0.16, 1, 0.3, 1);
            }

            .result-card:hover::before {
                height: 100%;
            }

            .card-header-row {
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                gap: 1.5rem;
            }

            .card-id-badge {
                font-family: monospace;
                font-size: 0.65rem;
                letter-spacing: 0.15em;
                background: rgba(255, 255, 255, 0.04);
                padding: 0.25rem 0.6rem;
                border-radius: 4px;
                color: var(--accent-secondary);
                border: 1px solid rgba(255, 255, 255, 0.05);
            }

            .card-title {
                font-family: var(--font-body);
                font-size: 1.35rem;
                font-weight: 700;
                color: var(--text-primary);
                line-height: 1.3;
                margin-top: 0.3rem;
            }

            .card-score-container {
                display: flex;
                flex-direction: column;
                align-items: flex-end;
                gap: 0.25rem;
            }

            .score-percentage {
                font-family: var(--font-display);
                font-size: 1.5rem;
                font-weight: 800;
                background: linear-gradient(135deg, var(--accent-primary) 0%, var(--accent-secondary) 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }

            .score-label {
                font-size: 0.6rem;
                font-weight: 600;
                letter-spacing: 0.1em;
                color: var(--text-muted);
                text-transform: uppercase;
            }

            .card-content {
                color: var(--text-secondary);
                font-size: 0.95rem;
                line-height: 1.6;
                font-weight: 300;
            }

            /* Custom Neon Energy Bar */
            .energy-track {
                width: 100%;
                height: 4px;
                background: rgba(255, 255, 255, 0.03);
                border-radius: 2px;
                overflow: hidden;
                position: relative;
            }

            .energy-fill {
                height: 100%;
                border-radius: 2px;
                background: linear-gradient(90deg, var(--accent-secondary), var(--accent-primary));
                box-shadow: 0 0 8px var(--accent-primary);
                width: 0%;
                transition: width 1.2s cubic-bezier(0.16, 1, 0.3, 1);
            }

            /* Pseudo-Cybernetic Stats Panel on each card */
            .card-cyber-meta {
                display: flex;
                gap: 1.5rem;
                font-family: monospace;
                font-size: 0.65rem;
                color: var(--text-muted);
                border-top: 1px solid rgba(255, 255, 255, 0.03);
                padding-top: 0.8rem;
            }

            .cyber-meta-item {
                display: flex;
                align-items: center;
                gap: 0.35rem;
            }

            .cyber-meta-icon {
                color: var(--accent-primary);
            }

            /* Empty state & loader */
            .loader {
                width: 40px;
                height: 40px;
                border: 3px solid rgba(0, 255, 135, 0.05);
                border-top-color: var(--accent-primary);
                border-radius: 50%;
                display: none;
                animation: spin 0.8s linear infinite;
                align-self: center;
                margin: 3rem 0;
            }

            @keyframes spin {
                to { transform: rotate(360deg); }
            }

            .initial-state {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                text-align: center;
                padding: 5rem 2rem;
                background: rgba(255, 255, 255, 0.01);
                border: 1px dashed rgba(255, 255, 255, 0.05);
                border-radius: 16px;
                color: var(--text-secondary);
                gap: 1.2rem;
                animation: panel-enter 1s ease;
            }

            .initial-state svg {
                width: 48px;
                height: 48px;
                stroke: var(--text-muted);
                transition: stroke 0.3s ease;
            }

            .initial-state:hover svg {
                stroke: var(--accent-primary);
            }

            .initial-state h3 {
                font-family: var(--font-display);
                text-transform: uppercase;
                font-size: 1.1rem;
                letter-spacing: 0.05em;
                color: var(--text-primary);
            }

            /* Entry Animations */
            @keyframes fade-in {
                from { opacity: 0; }
                to { opacity: 1; }
            }

            @keyframes panel-enter {
                from { opacity: 0; transform: translateY(15px); }
                to { opacity: 1; transform: translateY(0); }
            }

            footer {
                text-align: center;
                margin-top: auto;
                padding: 4rem 0 2rem 0;
                font-family: monospace;
                font-size: 0.65rem;
                letter-spacing: 0.2em;
                color: var(--text-muted);
                text-transform: uppercase;
            }

            footer a {
                color: var(--text-secondary);
                text-decoration: none;
                transition: color 0.2s ease;
            }

            footer a:hover {
                color: var(--accent-primary);
            }
        </style>
    </head>
    <body>
        <div class="vector-grid"></div>
        <div class="glow-sphere-1"></div>
        <div class="glow-sphere-2"></div>

        <div class="container">
            <header>
                <div class="brand-pre">Neural Engine</div>
                <h1>Kronos</h1>
                <p class="subtitle">Buscador semántico avanzado potenciado por ChromaDB y embeddings vectoriales conceptuales.</p>
                
                <div class="system-status">
                    <div class="status-item">
                        <span class="status-dot"></span>
                        <span>SYSTEM: OPERATIONAL</span>
                    </div>
                    <div class="status-item">
                        <span>MODEL: LOCAL_MINILM</span>
                    </div>
                    <div class="status-item" id="latencyIndicator">
                        <span>STORE: CHROMA_DB</span>
                    </div>
                </div>
            </header>

            <div class="search-panel">
                <form class="search-form" id="searchForm" onsubmit="event.preventDefault(); triggerSearch();">
                    <div class="search-input-container">
                        <input type="text" id="searchInput" placeholder="Introduce una consulta conceptual... (p.ej. diferencias de frontend)" required autocomplete="off">
                    </div>
                    <button type="submit">Buscar</button>
                </form>
                
                <div class="settings-row">
                    <div class="limit-control">
                        <label for="limitSelect">Cantidad de Resultados:</label>
                        <select id="limitSelect">
                            <option value="2">02</option>
                            <option value="3" selected>03</option>
                            <option value="5">05</option>
                            <option value="8">08</option>
                        </select>
                    </div>
                    
                    <div class="suggestions-container">
                        <span class="suggestions-label">Ideas:</span>
                        <div class="tags-wrapper">
                            <span class="tag-bracket" onclick="useExample('¿cómo hacer una API en Python?')">API Python</span>
                            <span class="tag-bracket" onclick="useExample('diferencias entre frameworks de frontend')">Frontend vs</span>
                            <span class="tag-bracket" onclick="useExample('herramientas para trabajar con modelos de lenguaje')">Agentes LLM</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="results-label" id="resultsHeader">
                <span>Resultados del Análisis Semántico</span>
            </div>

            <div class="loader" id="loader"></div>

            <div class="results-list" id="resultsList">
                <div class="initial-state">
                    <svg fill="none" stroke="currentColor" stroke-width="1.2" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.602 10.602z"></path>
                    </svg>
                    <div>
                        <h3>Introduce una búsqueda conceptual</h3>
                        <p style="font-size: 0.85rem; margin-top: 0.4rem; font-weight: 300;">El motor calculará la distancia matemática de los conceptos para encontrar coincidencias conceptuales.</p>
                    </div>
                </div>
            </div>
        </div>

        <footer>
            KRONOS_SYSTEM // v.1.0 &bull; <a href="#" onclick="alert('Lab de Búsqueda Semántica - Ironhack')">SYSTEM_INFO</a>
        </footer>

        <script>
            function useExample(text) {
                document.getElementById('searchInput').value = text;
                triggerSearch();
            }

            async function triggerSearch() {
                const query = document.getElementById('searchInput').value.trim();
                const limit = document.getElementById('limitSelect').value;
                if (!query) return;

                const resultsList = document.getElementById('resultsList');
                const loader = document.getElementById('loader');
                const resultsHeader = document.getElementById('resultsHeader');

                // Iniciar cargador
                loader.style.display = 'block';
                resultsList.innerHTML = '';
                resultsHeader.classList.remove('visible');

                const startTime = performance.now();

                try {
                    const response = await fetch(`/buscar?q=${encodeURIComponent(query)}&n=${limit}`);
                    if (!response.ok) throw new Error('Error de red');
                    
                    const data = await response.json();
                    const latency = Math.round(performance.now() - startTime);
                    
                    loader.style.display = 'none';

                    if (data.length === 0) {
                        resultsList.innerHTML = `
                            <div class="initial-state" style="animation: panel-enter 0.5s ease;">
                                <svg fill="none" stroke="currentColor" stroke-width="1.2" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z"></path>
                                </svg>
                                <div>
                                    <h3>No se encontraron coincidencias</h3>
                                    <p style="font-size: 0.85rem; margin-top: 0.4rem; font-weight: 300;">Intenta con otros términos que describan el concepto.</p>
                                </div>
                            </div>
                        `;
                        return;
                    }

                    resultsHeader.classList.add('visible');

                    data.forEach((item, index) => {
                        const score = item.score;
                        const percentage = Math.round(score * 100);
                        const distanceValue = item.distancia || (1 / score - 1).toFixed(4);
                        
                        // Latencia simulada de procesamiento interno por documento
                        const docLatency = (latency / data.length + (index * 2)).toFixed(1);

                        const card = document.createElement('div');
                        card.className = 'result-card';
                        card.style.transitionDelay = `${index * 0.08}s`;
                        
                        card.innerHTML = `
                            <div class="card-header-row">
                                <div>
                                    <span class="card-id-badge">ID_${item.id.padStart(2, '0')}</span>
                                    <h3 class="card-title">${item.titulo}</h3>
                                </div>
                                <div class="card-score-container">
                                    <span class="score-percentage">${percentage}%</span>
                                    <span class="score-label">Similitud</span>
                                </div>
                            </div>
                            
                            <div class="card-content">
                                ${item.contenido}
                            </div>
                            
                            <div class="energy-track">
                                <div class="energy-fill" id="fill-${index}"></div>
                            </div>
                            
                            <div class="card-cyber-meta">
                                <div class="cyber-meta-item">
                                    <span class="cyber-meta-icon">//</span>
                                    <span>DIST: ${distanceValue}</span>
                                </div>
                                <div class="cyber-meta-item">
                                    <span class="cyber-meta-icon">//</span>
                                    <span>PROC_TIME: ${docLatency}ms</span>
                                </div>
                                <div class="cyber-meta-item">
                                    <span class="cyber-meta-icon">//</span>
                                    <span>FIELD: CONTENT</span>
                                </div>
                            </div>
                        `;

                        resultsList.appendChild(card);
                        
                        // Transición suave de la barra de energía y de la tarjeta
                        setTimeout(() => {
                            card.classList.add('animate-in');
                            const fill = document.getElementById(`fill-${index}`);
                            if (fill) fill.style.width = `${percentage}%`;
                        }, 50);
                    });

                } catch (error) {
                    console.error(error);
                    loader.style.display = 'none';
                    resultsList.innerHTML = `
                        <div class="initial-state" style="color: #ef4444; border-color: rgba(239, 68, 68, 0.2);">
                            <h3>Fallo crítico en el motor de consulta</h3>
                            <p style="font-size: 0.85rem; margin-top: 0.4rem; font-weight: 300;">Asegúrate de que el servidor local y la base de datos de ChromaDB estén activos.</p>
                        </div>
                    `;
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content

# Endpoint de búsqueda que responde JSON
@app.get("/buscar")
def buscar_api(q: str = Query(..., description="Consulta semántica"), n: int = Query(3, description="Número de resultados")):
    resultados = buscar(q, n_resultados=n)
    return resultados
