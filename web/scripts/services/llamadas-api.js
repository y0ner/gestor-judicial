// =========================================================================
//  SERVICIO DE API - LLAMADAS
// =========================================================================
// Llamadas a backend para registro de llamadas

async function registerCall(datosProceso, detallesLlamada) {
    return await eel.registrar_llamada(datosProceso, detallesLlamada)();
}

async function updateCall(rowIndex, datos) {
    return await eel.actualizar_registro_llamada(rowIndex, datos)();
}

async function deleteCall(rowIndex) {
    return await eel.eliminar_registro_llamada(rowIndex)();
}
