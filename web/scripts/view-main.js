// =========================================================================
//  LÓGICA DE VISTA PRINCIPAL (COMPARADOR)
// =========================================================================
// Este archivo contiene toda la lógica de renderizado y manejo de eventos
// para la vista "Principal".

/**
 * Llena el selector de juzgados (vista Principal) y el filtro del historial con los
 * juzgados definidos en config.json.
 * @param {object} config - La configuración devuelta por get_config().
 */
function poblarSelectoresJuzgados(config) {
    const juzgados = Object.keys((config && config.juzgados) || {});
    const selector = document.getElementById('selector-juzgado');
    if (selector) {
        selector.innerHTML = '';
        juzgados.forEach(nombre => selector.add(new Option(nombre, nombre)));
    }
    const filtro = document.getElementById('filtro-juzgado');
    if (filtro) {
        filtro.querySelectorAll('option:not([value="todos"])').forEach(o => o.remove());
        juzgados.forEach(nombre => filtro.add(new Option(nombre, nombre)));
    }
}

/**
 * Renderiza la lista de archivos PDF disponibles para un juzgado.
 * @param {string[]} archivos - Un array con los nombres de los archivos.
 * @param {string} juzgado - El nombre del juzgado seleccionado.
 */
function renderizarListaPDFs(archivos, juzgado) {
    let listaHTML = document.getElementById('lista-pdf');
    listaHTML.innerHTML = '';
    if (archivos.length === 0) {
        listaHTML.innerHTML = '<li>No se encontraron archivos PDF en la carpeta configurada.</li>';
    } else {
        archivos.forEach((archivo, index) => {
            let li = document.createElement('li');
            li.classList.add('row-fade-in');
            li.style.animationDelay = `${index * 30}ms`;
            // La llamada a comparar() está en api.js, que es accesible globalmente.
            li.innerHTML = `<span>${archivo}</span> <button class="btn btn-danger btn-sm" onclick="comparar('${juzgado}', '${archivo}')">Comparar</button>`;
            listaHTML.appendChild(li);
        });
    }
}

/**
 * Renderiza los resultados de la comparación de radicados en la UI.
 * @param {object} resultado - El objeto de resultado devuelto por Python.
 * @param {string} juzgado - El nombre del juzgado.
 * @param {string} archivo - El nombre del archivo PDF comparado.
 */
function renderizarResultadosComparacion(resultado, juzgado, archivo) {
    const areaResultados = document.getElementById('area-resultados');

    if (resultado.error) {
        areaResultados.innerHTML = `<p style="color: red;">Error: ${resultado.error}</p>`;
        return;
    }

    if (resultado.coincidencias.length === 0) {
        areaResultados.innerHTML = '<p>No se encontraron coincidencias en este archivo.</p>';
        return;
    }

    areaResultados.innerHTML = `
            <p>Se encontraron <strong>${resultado.coincidencias.length}</strong> coincidencias para el archivo <strong>${archivo}</strong>.</p>
            <ul class="lista-resultados-comparacion">
                ${resultado.coincidencias.map(radicado => `
                    <li>
                        <div class="radicado-cell-content">
                            <span class="radicado-text">${radicado}</span>
                            <span class="material-icons copy-icon" title="Copiar Radicado">content_copy</span>
                        </div>
                    </li>
                `).join('')}
            </ul>
            <div class="action-buttons">
                <button class="btn btn-secondary" onclick="abrirPDF('${juzgado}', '${archivo}')">
                    <span class="material-icons">picture_as_pdf</span>Abrir PDF
                </button>
                <button class="btn btn-primary" onclick="iniciarBusquedaWeb('${juzgado}')" title="Iniciar búsqueda automática en la web del juzgado">
                    <span class="material-icons">travel_explore</span> Ir a la Web
                </button>
            </div>
        `;
}