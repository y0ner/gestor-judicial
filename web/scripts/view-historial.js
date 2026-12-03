// =========================================================================
//  LÓGICA DE VISTA HISTORIAL
// =========================================================================
// Este archivo contiene toda la lógica para la vista "Historial".

let historialCompleto = [];
let historialFiltrado = [];

function renderizarHistorial(historial) {
    historialCompleto = historial || [];
    historialFiltrado = [...historialCompleto];
    
    actualizarEstadisticas();
    renderizarListaHistorial();
}

function actualizarEstadisticas() {
    const totalCoincidencias = historialFiltrado.length;
    const juzgadosUnicos = new Set(historialFiltrado.map(item => item.juzgado));
    const archivosUnicos = new Set(historialFiltrado.map(item => item.archivo_origen));
    
    const hoy = new Date();
    const hace7Dias = new Date(hoy.getTime() - 7 * 24 * 60 * 60 * 1000);
    const hace30Dias = new Date(hoy.getTime() - 30 * 24 * 60 * 60 * 1000);
    
    const coincidenciasHoy = historialFiltrado.filter(item => {
        const fechaItem = new Date(item.fecha);
        return fechaItem.toDateString() === hoy.toDateString();
    }).length;
    
    const coincidencias7Dias = historialFiltrado.filter(item => {
        return new Date(item.fecha) >= hace7Dias;
    }).length;
    
    const coincidencias30Dias = historialFiltrado.filter(item => {
        return new Date(item.fecha) >= hace30Dias;
    }).length;
    
    // Actualizar el HTML de estadísticas
    const statsContainer = document.getElementById('historial-stats');
    if (statsContainer) {
        statsContainer.innerHTML = `
            <div class="stats-grid">
                <div class="stat-card stat-total">
                    <div class="stat-icon">
                        <span class="material-icons">done_all</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${totalCoincidencias}</span>
                        <span class="stat-label">Total Coincidencias</span>
                    </div>
                </div>
                
                <div class="stat-card stat-today">
                    <div class="stat-icon">
                        <span class="material-icons">today</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${coincidenciasHoy}</span>
                        <span class="stat-label">Hoy</span>
                    </div>
                </div>
                
                <div class="stat-card stat-week">
                    <div class="stat-icon">
                        <span class="material-icons">date_range</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${coincidencias7Dias}</span>
                        <span class="stat-label">Últimos 7 días</span>
                    </div>
                </div>
                
                <div class="stat-card stat-month">
                    <div class="stat-icon">
                        <span class="material-icons">calendar_month</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${coincidencias30Dias}</span>
                        <span class="stat-label">Últimos 30 días</span>
                    </div>
                </div>
                
                <div class="stat-card stat-courts">
                    <div class="stat-icon">
                        <span class="material-icons">business</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${juzgadosUnicos.size}</span>
                        <span class="stat-label">Juzgados</span>
                    </div>
                </div>
                
                <div class="stat-card stat-files">
                    <div class="stat-icon">
                        <span class="material-icons">description</span>
                    </div>
                    <div class="stat-content">
                        <span class="stat-number">${archivosUnicos.size}</span>
                        <span class="stat-label">Archivos</span>
                    </div>
                </div>
            </div>
        `;
    }
}

function filtrarPorJuzgado(juzgado) {
    if (juzgado === 'todos') {
        historialFiltrado = [...historialCompleto];
    } else {
        historialFiltrado = historialCompleto.filter(item => {
            const juzgadoItem = String(item.juzgado).trim().toLowerCase();
            const juzgadoFiltro = String(juzgado).trim().toLowerCase();
            return juzgadoItem === juzgadoFiltro;
        });
    }
    
    // Combinar con búsqueda actual si existe
    const searchInput = document.getElementById('historial-busqueda');
    if (searchInput && searchInput.value.trim()) {
        const termino = searchInput.value.toLowerCase();
        historialFiltrado = historialFiltrado.filter(item =>
            item.radicado.toLowerCase().includes(termino) ||
            item.archivo_origen.toLowerCase().includes(termino) ||
            item.juzgado.toLowerCase().includes(termino)
        );
    }
    
    actualizarEstadisticas();
    renderizarListaHistorial();
}

function buscarEnHistorial(termino) {
    let resultados = [...historialCompleto];
    
    // Aplicar búsqueda
    if (termino.trim()) {
        const termino_lower = termino.toLowerCase();
        resultados = resultados.filter(item => 
            item.radicado.toLowerCase().includes(termino_lower) ||
            item.archivo_origen.toLowerCase().includes(termino_lower) ||
            item.juzgado.toLowerCase().includes(termino_lower)
        );
    }
    
    // Aplicar filtro de juzgado si existe
    const filtroSelect = document.getElementById('filtro-juzgado');
    if (filtroSelect && filtroSelect.value !== 'todos') {
        const juzgadoFiltro = filtroSelect.value.toLowerCase();
        resultados = resultados.filter(item => 
            String(item.juzgado).trim().toLowerCase() === juzgadoFiltro
        );
    }
    
    historialFiltrado = resultados;
    actualizarEstadisticas();
    renderizarListaHistorial();
}

function renderizarListaHistorial() {
    const listaHistorial = document.getElementById('lista-historial');
    listaHistorial.innerHTML = '';

    if (!historialFiltrado || historialFiltrado.length === 0) {
        listaHistorial.innerHTML = `
            <div class="historial-empty">
                <span class="material-icons">inbox</span>
                <p>No se han encontrado coincidencias.</p>
            </div>
        `;
        return;
    }

    // Agrupar por fecha
    const agrupadas = agruparPorFecha(historialFiltrado);
    
    Object.keys(agrupadas).forEach((fechaGrupo, groupIndex) => {
        // Crear encabezado del grupo
        const groupHeader = document.createElement('li');
        groupHeader.className = 'historial-group-header';
        groupHeader.style.animationDelay = `${groupIndex * 50}ms`;
        groupHeader.innerHTML = `
            <span class="group-date">${fechaGrupo}</span>
            <span class="group-count">${agrupadas[fechaGrupo].length} coincidencias</span>
        `;
        listaHistorial.appendChild(groupHeader);
        
        // Agregar items del grupo
        agrupadas[fechaGrupo].forEach((item, index) => {
            const li = document.createElement('li');
            li.className = 'historial-item-simple row-fade-in';
            li.style.animationDelay = `${(groupIndex * 50) + (index * 30) + 50}ms`;

            const fechaCompleta = new Date(item.fecha).toLocaleString('es-CO', {
                day: '2-digit', month: '2-digit', year: 'numeric',
                hour: '2-digit', minute: '2-digit'
            });
            
            const juzgadoLabel = item.juzgado === '001' ? 'Juzgado 001' : 
                               item.juzgado === '002' ? 'Juzgado 002' : item.juzgado;

            li.innerHTML = `
                <div class="historial-item-contenido">
                    <span class="material-icons check-icon">check_circle</span>
                    <div class="historial-item-text">
                        <p>Radicado <strong>${item.radicado}</strong> encontrado</p>
                        <small>
                            <span class="badge badge-juzgado">${juzgadoLabel}</span>
                            <span class="badge badge-archivo">${item.archivo_origen}</span>
                        </small>
                    </div>
                </div>
                <div class="historial-item-fecha">
                    <small class="fecha-exacta">${fechaCompleta}</small>
                    <button class="btn btn-pdf" onclick="abrirPDF('${item.juzgado}', '${item.archivo_origen}')" title="Abrir PDF original">
                        <span class="material-icons">picture_as_pdf</span>
                    </button>
                </div>
            `;
            listaHistorial.appendChild(li);
        });
    });
}

function agruparPorFecha(historial) {
    const hoy = new Date();
    hoy.setHours(0, 0, 0, 0);
    
    const ayer = new Date(hoy);
    ayer.setDate(ayer.getDate() - 1);
    
    const hace7Dias = new Date(hoy);
    hace7Dias.setDate(hace7Dias.getDate() - 7);
    
    const agrupadas = {
        'Hoy': [],
        'Ayer': [],
        'Últimos 7 días': [],
        'Más antiguo': []
    };
    
    historial.forEach(item => {
        const fechaItem = new Date(item.fecha);
        fechaItem.setHours(0, 0, 0, 0);
        
        if (fechaItem.getTime() === hoy.getTime()) {
            agrupadas['Hoy'].push(item);
        } else if (fechaItem.getTime() === ayer.getTime()) {
            agrupadas['Ayer'].push(item);
        } else if (fechaItem >= hace7Dias) {
            agrupadas['Últimos 7 días'].push(item);
        } else {
            agrupadas['Más antiguo'].push(item);
        }
    });
    
    // Limpiar grupos vacíos
    Object.keys(agrupadas).forEach(key => {
        if (agrupadas[key].length === 0) delete agrupadas[key];
    });
    
    return agrupadas;
}