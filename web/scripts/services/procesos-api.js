// =========================================================================
//  SERVICIO DE API - PROCESOS
// =========================================================================
// Llamadas a backend para operaciones de procesos

async function getProcesos(sheetName, forceRefresh = false) {
    return await eel.obtener_datos_google_sheets(sheetName, forceRefresh)();
}

async function addProceso(sheetName, datos) {
    return await eel.agregar_proceso_google_sheets(sheetName, datos)();
}

async function updateProceso(sheetName, rowIndex, datos) {
    return await eel.actualizar_fila_google_sheets(sheetName, rowIndex, datos)();
}

async function deleteProceso(sheetName, rowIndex) {
    return await eel.eliminar_proceso_google_sheets(sheetName, rowIndex)();
}

async function moveProceso(sourceSheet, targetSheet, rowIndex) {
    return await eel.mover_proceso_google_sheets(sourceSheet, targetSheet, rowIndex)();
}

// Alias para backward compatibility con view-procesos.js
async function getProcesosDatos(sheetName, forceRefresh = false) {
    return await getProcesos(sheetName, forceRefresh);
}
