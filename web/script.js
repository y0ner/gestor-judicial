// =========================================================================
//  FUNCIONES DE AYUDA PARA CACHÉ LOCAL (LocalStorage)
// =========================================================================

/**
 * Compara dos objetos para ver si son idénticos.
 * Usado para saber si los datos del servidor son diferentes a los del caché.
 */
function deepEqual(obj1, obj2) {
    return JSON.stringify(obj1) === JSON.stringify(obj2);
}

/**
 * Guarda datos en el localStorage del navegador para carga instantánea.
 */
function saveToLocalStorage(key, data) {
    try {
        localStorage.setItem(key, JSON.stringify(data));
    } catch (e) {
        console.error(`Error guardando en localStorage para la clave ${key}:`, e);
    }
}

/**
 * Carga datos desde el localStorage.
 */
function loadFromLocalStorage(key) {
    try {
        const itemStr = localStorage.getItem(key);
        return itemStr ? JSON.parse(itemStr) : null;
    } catch (e) {
        console.error(`Error cargando desde localStorage para la clave ${key}:`, e);
        return null;
    }
}

/**
 * Decide si se debe usar el caché o no.
 * @param {string} key - La clave del caché en localStorage.
 * @param {boolean} forceRefresh - Si se debe forzar la recarga.
 * @returns {boolean} - True si se debe usar el caché.
 */
function shouldUseCache(key, forceRefresh) {
    return !forceRefresh && loadFromLocalStorage(key);
}

/**
 * Maneja la respuesta del servidor.
 * Verifica si la respuesta fue exitosa y muestra un mensaje de error si no lo fue.
 * @param {Object} response - La respuesta del servidor.
 * @param {HTMLElement} contenedor - Elemento donde mostrar el error (opcional).
 * @returns {boolean} - True si la respuesta fue exitosa, false en caso contrario.
 */
function manejarRespuesta(response, contenedor = null) {
    if (!response) {
        console.error("Respuesta nula o indefinida");
        if (contenedor) {
            contenedor.innerHTML = '<p style="color: red;">Error: No se recibió respuesta del servidor</p>';
        }
        return false;
    }

    // Verificar si la respuesta tiene un campo "success"
    if (response.success === false) {
        console.error("Error en la respuesta:", response.message || "Error desconocido");
        if (contenedor) {
            contenedor.innerHTML = `<p style="color: red;">Error: ${response.message || "Error desconocido"}</p>`;
        }
        return false;
    }

    // Si llega aquí, la respuesta fue exitosa
    return true;
}

document.addEventListener('DOMContentLoaded', function () {
    // --- OBTENER ELEMENTOS DEL DOM ---
    setupNavigation(); // Configura la navegación principal y de pestañas

    // --- CONFIGURACIÓN DE OTROS LISTENERS ---
    setupEventListeners();
    setupScrollToTopButton(); // ¡NUEVO! Activar el botón de scroll

    document.getElementById('selector-juzgado').addEventListener('change', cargarArchivosPDF);


    // --- LÓGICA PARA CERRAR MENÚS DESPLEGABLES AL HACER CLIC FUERA ---
    document.addEventListener('click', (e) => {
        const filtroModal = document.getElementById('filtro-caja-modal');
        const filtroBtn = document.getElementById('filtro-caja-btn');
        // ¡CORRECCIÓN! Se cierra solo si el clic es fuera del botón Y fuera del modal.
        if (filtroModal && !filtroModal.classList.contains('hidden') && !filtroBtn.contains(e.target) && !filtroModal.contains(e.target)) {
            filtroModal.classList.add('hidden');
            filtroBtn.setAttribute('aria-expanded', 'false');
        }
    });
    // --- ¡NUEVA MEJORA DE UX! CERRAR MODAL DE FILTRO AL HACER SCROLL ---
    window.addEventListener('scroll', () => {
        const filtroModal = document.getElementById('filtro-caja-modal');
        if (filtroModal && !filtroModal.classList.contains('hidden')) {
            filtroModal.classList.add('hidden');
            document.getElementById('filtro-caja-btn').setAttribute('aria-expanded', 'false');
        }
    });

    iniciarApp();
});

/**
 * Carga inicial de la aplicación: juzgados de la configuración, PDF del primero y
 * precarga de todos los datos en segundo plano.
 */
async function iniciarApp() {
    if (!(await verificarSesion())) {
        mostrarLogin();
        return;
    }
    const config = await eel.get_config()();
    poblarSelectoresJuzgados(config);
    cargarArchivosPDF();
    precargarDatosPesados();
}

function setupEventListeners() {
    // VISTA LISTADO DE PROCESOS
    const btnAbrirModalAgregar = document.getElementById('btn-abrir-modal-agregar');
    if (btnAbrirModalAgregar) btnAbrirModalAgregar.addEventListener('click', abrirModalParaAgregar);
    
    // --- ¡NUEVO! Adaptar el texto del botón "Agregar" según la pestaña ---
    const btnAgregarTexto = btnAbrirModalAgregar.querySelector('.btn-text');
    if (btnAgregarTexto) { // Este if es redundante si el anterior ya se cumplió, pero es seguro.
        btnAgregarTexto.textContent = (activeSheetName === 'Llamadas')
            ? 'Registrar Llamada' : 'Agregar Proceso';
    }

    const inputBusqueda = document.getElementById('input-busqueda');
    if (inputBusqueda) {
        inputBusqueda.addEventListener('input', () => {
            const termino = inputBusqueda.value.toLowerCase().trim();
            const procesosFiltrados = todosLosProcesos.filter(p => Object.values(p).join(' ').toLowerCase().includes(termino));
            renderTable(procesosFiltrados);
        });
    }
    // NUEVO: Listener para el filtro de caja rediseñado
    const filtroCajaBtn = document.getElementById('filtro-caja-btn');
    if (filtroCajaBtn) {
        filtroCajaBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // Evita que el listener del documento lo cierre inmediatamente
            // Usamos requestAnimationFrame para asegurar que el posicionamiento se calcule después de cualquier renderizado pendiente.
            requestAnimationFrame(() => {
                positionFilterModal();
            });
            const modal = document.getElementById('filtro-caja-modal');
            const isHidden = modal.classList.toggle('hidden');
            // Actualizar el estado para accesibilidad
            filtroCajaBtn.setAttribute('aria-expanded', !isHidden);
        });
    }

    // --- ¡NUEVO! Listener para copiar radicados en la vista principal ---
    const areaResultados = document.getElementById('area-resultados');
    if (areaResultados) {
        areaResultados.addEventListener('click', (e) => {
            const copyBtn = e.target.closest('.copy-icon');
            if (copyBtn) {
                const radicadoText = copyBtn.parentElement.querySelector('.radicado-text').innerText;
                navigator.clipboard.writeText(radicadoText).then(() => {
                    copyBtn.innerText = 'done';
                    copyBtn.style.color = 'var(--color-exito)';
                    setTimeout(() => {
                        copyBtn.innerText = 'content_copy';
                        copyBtn.style.color = '';
                    }, 1500);
                }).catch(err => {
                    console.error('Error al copiar el radicado:', err);
                });
            }
        });
    }

    // --- ¡NUEVO! Listener para el botón de imprimir ---
    const btnImprimirLlamadas = document.getElementById('btn-imprimir-llamadas');
    if (btnImprimirLlamadas) {
        btnImprimirLlamadas.addEventListener('click', () => window.print());
    }


    // VISTA TAREAS
    const btnAgregarTarea = document.getElementById('btn-agregar-tarea');
    if (btnAgregarTarea) btnAgregarTarea.addEventListener('click', () => {
        const input = document.getElementById('input-nueva-tarea');
        const textoTarea = input.value.trim();
        if (!textoTarea) return;
        agregarTarea(textoTarea); // Llama a la función de la API
        input.value = ''; // Limpiar inmediatamente
    });

    // VISTA CONFIGURACIÓN
    const btnSelectEstados = document.getElementById('btn-select-estados');
    if (btnSelectEstados) btnSelectEstados.addEventListener('click', selectEstadosFolder);
    const btnSaveConfig = document.getElementById('btn-save-config');
    if (btnSaveConfig) btnSaveConfig.addEventListener('click', saveConfiguration);
    
    const btnCrearCaja = document.getElementById('btn-crear-caja');
    if (btnCrearCaja) btnCrearCaja.addEventListener('click', () => {
        const inputCaja = document.getElementById('input-nueva-caja');
        const nuevoNumeroCaja = inputCaja.value.trim();
        if (!nuevoNumeroCaja || isNaN(nuevoNumeroCaja)) {
            showCustomAlert("Por favor, ingrese un número de caja válido.", "Error");
            return;
        }
        crearCaja(nuevoNumeroCaja); // Llama a la función de la API
        inputCaja.value = ''; // Limpiar el input inmediatamente
    });

    const btnCrearEstado = document.getElementById('btn-crear-estado');
    if (btnCrearEstado) btnCrearEstado.addEventListener('click', manejarCreacionEstado);


    // --- LISTENERS DE UI GLOBALES (delegados a ui.js) ---
    setupHamburgerMenu();
    setupMainModalListeners();
    setupCustomTooltip();

    // --- ¡NUEVO! Lógica para pestañas de TAREAS en responsive ---
    const taskTabLinks = document.querySelectorAll('.tab-link-tareas');
    if (taskTabLinks.length > 0) {
        const colPendientes = document.getElementById('columna-tareas-pendientes');
        const colCompletadas = document.getElementById('columna-tareas-completadas');

        taskTabLinks.forEach(link => {
            link.addEventListener('click', () => {
                const targetCol = link.dataset.columna;

                taskTabLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');

                colPendientes.classList.toggle('hidden-responsive', targetCol !== 'pendientes');
                colCompletadas.classList.toggle('hidden-responsive', targetCol !== 'completadas');
            });
        });
    }
}

// =========================================================================
//  LOADER, MANEJO DE ERRORES Y RECARGA
// =========================================================================

function manejarRespuesta(respuesta, contenedor) {
    if (respuesta.success) return true;
    if (respuesta.error === 'sesion') {
        mostrarLogin();
        return false;
    }
    const mensaje = respuesta.message || respuesta.error || 'Ocurrió un error desconocido.';
    if (contenedor) contenedor.innerHTML = `<p style="color: red;">${mensaje}</p>`; // Para errores de carga de tabla
    else showCustomAlert(mensaje, 'Error'); // Usar el nuevo modal de alerta
    return false;
}

function recargarVistaActiva(force = false) {
    switch (vistaActiva) {
        case 'listado-procesos':
            // Limpiar la búsqueda al navegar manualmente a la vista
            const inputBusqueda = document.getElementById('input-busqueda');
            if (inputBusqueda) inputBusqueda.value = '';
            cargarListadoProcesos(force);
            break;
        case 'tareas':
            cargarTareas(force);
            break;
        case 'historial':
            cargarHistorial();
            break;
        case 'configuracion':
            loadConfigIntoView();
            break;
    }
}