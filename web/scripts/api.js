// =========================================================================
//  MÓDULO DE API (Comunicación con Python/Eel)
// =========================================================================
// Este archivo centraliza todas las llamadas al backend (Python a través de Eel).
// Ningún otro archivo debería llamar a `eel` directamente.

// --- Exponer funciones de JS a Python ---
// Estas funciones son los puntos de entrada que Python puede llamar.
eel.expose(initial_data_loaded_callback);
eel.expose(operation_complete_callback);

/**
 * Callback para la carga inicial de datos en segundo plano.
 * Se llama desde Python cuando todos los datos de las hojas están listos.
 */
function initial_data_loaded_callback(response) {
    const statusIndicator = document.getElementById('sync-status');
    if (manejarRespuesta(response)) {
        const datos = response.data;
        // Distribuimos los datos recibidos en el caché local.
        ALL_SHEET_NAMES.forEach(sheetName => saveToLocalStorage(`cache_procesos_${sheetName}`, datos[sheetName] || []));
        saveToLocalStorage('cache_tareas', datos['Tareas'] || []);

        // También actualizamos los cachés globales de JS
        todasLasCajas = datos['cajas'] || [];
        todosLosEstados = datos['estados'] || [];

        console.log("¡Precarga de datos completada y guardada en caché local!");
        if (statusIndicator) {
            statusIndicator.classList.add('synced');
            statusIndicator.title = 'Datos sincronizados y listos.';
        }

        // Comprobar si la navegación a procesos estaba pendiente
        const navLinkProcesos = document.getElementById('nav-link-procesos');
        if (navLinkProcesos && navLinkProcesos.classList.contains('nav-link-loading')) {
            console.log("Datos cargados, completando navegación a Listado de Procesos.");
            navLinkProcesos.classList.remove('nav-link-loading');
            navigateToVista('listado-procesos'); // Llama a la función de navegación global
        }
    } else {
        console.error("Error durante la precarga de datos (batch):", response.message);
        if (statusIndicator) {
            statusIndicator.style.backgroundColor = 'var(--color-peligro)';
            statusIndicator.title = 'Error al sincronizar datos.';
        }
    }
}

/**
 * Callback genérico para operaciones de escritura (guardar, editar, eliminar).
 * Se llama desde Python cuando una operación en segundo plano ha terminado.
 */
function operation_complete_callback(response) {
    // Siempre ocultar loader primero
    hideLoader();
    
    if (manejarRespuesta(response)) {
        // Si la operación fue exitosa, cerramos el modal
        cerrarModal();
        
        // En lugar de recargar todo, solo refrescamos la vista actual de forma eficiente
        // Esto evita loops de loader
        requestAnimationFrame(() => {
            if (vistaActiva === 'listado-procesos') {
                // Para procesos, solo refrescamos SIN mostrar loader si ya está cargado
                refrescarYFiltrarProcesos();
            } else if (vistaActiva === 'tareas') {
                cargarTareas(true);
            } else if (vistaActiva === 'historial') {
                cargarHistorial();
            }
        });
    }
}

// =========================================================================
//  Llamadas a Python (Funciones expuestas por Eel)
// =========================================================================

// --- Carga Inicial ---
function precargarDatosPesados() {
    const statusIndicator = document.getElementById('sync-status');
    if (statusIndicator) {
        statusIndicator.classList.remove('hidden', 'synced');
        statusIndicator.title = 'Sincronizando datos en segundo plano...';
    }
    console.log("Iniciando precarga de datos optimizada (batch)...");
    eel.start_initial_data_load()(); // Dispara la carga en segundo plano en Python - direct eel call
}

// --- Vista Principal (Comparador) ---
async function abrirPDF(juzgado, archivo) {
    console.log(`Solicitando abrir: ${archivo}`);
    return await eel.abrir_pdf(juzgado, archivo)();
}

async function comparar(juzgado, archivo) {
    let areaResultados = document.getElementById('area-resultados');
    areaResultados.innerHTML = '<p>Procesando, por favor espere...</p>';
    const compareButtons = document.querySelectorAll('#lista-pdf button');
    compareButtons.forEach(btn => btn.disabled = true);

    try {
        let resultado = await eel.comparar_radicados_gui(juzgado, archivo)();
        renderizarResultadosComparacion(resultado, juzgado, archivo); // Llama a una función de UI
    } catch (error) {
        console.error("Error en la comparación:", error);
        areaResultados.innerHTML = '<p style="color: red;">Ocurrió un error inesperado al comparar.</p>';
    } finally {
        compareButtons.forEach(btn => btn.disabled = false);
    }
}

async function cargarArchivosPDF() {
    let juzgado = document.getElementById('selector-juzgado').value;
    try {
        let archivos = await eel.listar_archivos_pdf(juzgado)();
        renderizarListaPDFs(archivos, juzgado); // Llama a una función de UI
    } catch (error) {
        console.error("Error al cargar archivos PDF:", error);
        document.getElementById('lista-pdf').innerHTML = '<li>Error al cargar archivos.</li>';
    }
}

async function iniciarBusquedaWeb(juzgadoDesdeBoton = null) {
    const juzgado = juzgadoDesdeBoton || document.getElementById('selector-juzgado').value;
    if (!juzgado) {
        showCustomAlert("Por favor, seleccione un juzgado primero.", "Aviso");
        return;
    }
    showLoader(); // Mostrar barra de carga
    try {
        const response = await eel.iniciar_busqueda_automatica(juzgado)();
        // Solo si success es explícitamente false, mostrar error
        if (response && response.success === false) {
            showCustomAlert(response.message, "Error al iniciar el bot");
            hideLoader();
        } else {
            // Éxito silencioso - ocultar loader después de un delay para que el usuario vea que algo pasó
            setTimeout(() => hideLoader(), 1500);
        }
    } catch (error) {
        console.error("Error en iniciarBusquedaWeb:", error);
        hideLoader();
    }
}

// --- Vista Historial ---
async function cargarHistorial() {
    let listaHistorial = document.getElementById('lista-historial');
    listaHistorial.innerHTML = '<p>Cargando historial...</p>';
    try {
        let historial = await getHistorial();
        renderizarHistorial(historial); // Llama a una función de UI
    } catch (error) {
        console.error("Error al cargar el historial:", error);
        listaHistorial.innerHTML = '<p>Ocurrió un error al cargar el historial.</p>';
    }
}

// --- Vista Configuración ---
async function selectEstadosFolder() {
    const folder = await eel.select_folder()();
    if (folder) document.getElementById('config-estados-folder').value = folder;
}

async function saveConfiguration() {
    const newConfig = {
        estados_folder: document.getElementById('config-estados-folder').value
    };
    const response = await saveConfig(newConfig);
    mostrarFeedbackGuardado(response); // Llama a una función de UI
}

async function loadConfigIntoView() {
    const config = await getConfig();
    renderizarConfiguracion(config); // Llama a una función de UI
}

function crearCaja(nuevoNumeroCaja) {
    showLoader();
    addBox(nuevoNumeroCaja); // La respuesta se maneja en operation_complete_callback
}

function crearEstado(nuevoEstado, nuevoColor) {
    showLoader();
    addState(nuevoEstado, nuevoColor); // La respuesta se maneja en operation_complete_callback
}

// --- Vista Tareas ---
async function cargarTareas(forceRefresh = false) {
    const listaPendientes = document.getElementById('lista-tareas-pendientes');
    if (shouldUseCache('cache_tareas', forceRefresh)) {
        todasLasTareas = loadFromLocalStorage('cache_tareas');
        renderTareas(todasLasTareas);
    } else {
        showLoader();
    }

    try {
        const respuesta = await getTareas(forceRefresh);
        if (manejarRespuesta(respuesta, listaPendientes)) {
            const nuevasTareas = respuesta.data;
            if (!deepEqual(nuevasTareas, todasLasTareas)) {
                todasLasTareas = nuevasTareas;
                renderTareas(todasLasTareas);
                saveToLocalStorage('cache_tareas', nuevasTareas);
            }
        }
    } finally {
        hideLoader();
    }
}

function agregarTarea(textoTarea) {
    showLoader();
    addTarea(textoTarea);
}

function manejarCambioEstadoTarea(textoTarea, nuevoEstado) {
    showLoader();
    updateTareaStatus(textoTarea, nuevoEstado);
}

function solicitarEliminacionTarea(textoTarea) {
    showLoader();
    deleteTarea(textoTarea);
}

// --- Vista Procesos ---
async function cargarListadoProcesos(forceRefresh = false) {
    const contenedor = document.getElementById('contenedor-tabla-procesos');
    const cacheKey = `cache_procesos_${activeSheetName}`;

    // Solo mostrar loader si forzamos refresh O si NO hay caché
    const shouldShowLoader = forceRefresh || !shouldUseCache(cacheKey, forceRefresh);

    if (shouldUseCache(cacheKey, forceRefresh)) {
        todosLosProcesos = loadFromLocalStorage(cacheKey);
        // Aplicar filtro guardado si existe
        if (filtroActivoCaja) {
            filtrarPorCaja(filtroActivoCaja);
        } else {
            renderTable(todosLosProcesos);
        }
    } else if (shouldShowLoader) {
        showLoader();
    }

    try {
        await cargarYCachearEstados(forceRefresh);
        const respuesta = await getProcesos(activeSheetName, forceRefresh);
        if (manejarRespuesta(respuesta, contenedor)) {
            const nuevosProcesos = respuesta.data;
            if (!deepEqual(nuevosProcesos, todosLosProcesos)) {
                todosLosProcesos = nuevosProcesos;
                // Aplicar filtro guardado si existe
                if (filtroActivoCaja) {
                    filtrarPorCaja(filtroActivoCaja);
                } else {
                    renderTable(todosLosProcesos);
                }
                saveToLocalStorage(cacheKey, nuevosProcesos);
            }
        }
    } finally {
        // Usar setTimeout de 0 para asegurar que el render termine antes de ocultar loader
        if (shouldShowLoader) {
            setTimeout(() => hideLoader(), 10);
        }
    }
}

function guardarCambiosProceso(rowIndex, datosParaActualizar) {
    showLoader();
    updateProceso(activeSheetName, rowIndex, datosParaActualizar);
}

function agregarNuevoProceso(nuevoProceso) {
    showLoader();
    addProceso(activeSheetName, nuevoProceso);
}

function solicitarEliminacion(rowIndex) {
    showLoader();
    deleteProceso(activeSheetName, rowIndex);
}

function solicitarArchivado(rowIndex) {
    showLoader();
    moveProceso(activeSheetName, 'Archivados', rowIndex);
}

function solicitarDesarchivado(targetSheet, rowIndex, numCaja, lugarCaja) {
    showLoader();
    // Del archivo (hoja activa) a la hoja elegida.
    moveProceso(activeSheetName, targetSheet, rowIndex);
}

function guardarPromocion(sourceRowIndex, datosNuevos) {
    showLoader();
    const targetSheet = document.getElementById('modal-target-sheet').value;
    // El backend actualiza el poder (mismo id) y lo deja en la hoja destino.
    updateProceso(targetSheet, sourceRowIndex, datosNuevos);
}

// --- Vista Llamadas ---
function registrarLlamada(proceso, detalles) {
    showLoader();
    registerCall(proceso, detalles);
}

function actualizarRegistroLlamada(rowIndex, detalles) {
    showLoader();
    updateCall(rowIndex, { 'DETALLES DE LA LLAMADA': detalles });
}

function solicitarEliminacionLlamada(rowIndex) {
    showLoader();
    deleteCall(rowIndex);
}

// --- Carga de datos de soporte (Cajas, Estados) ---
async function cargarYCachearEstados(forceRefresh = false) {
    if (!forceRefresh && todosLosEstados.length > 0) return;
    const respuesta = await getStates();
    if (manejarRespuesta(respuesta)) {
        todosLosEstados = respuesta.data;
    }
}

async function cargarYCachearCajas(forceRefresh = false) {
    if (!forceRefresh && todasLasCajas.length > 0) return;
    const respuesta = await getBoxes(forceRefresh);
    if (manejarRespuesta(respuesta)) {
        todasLasCajas = respuesta.data;
    }
}