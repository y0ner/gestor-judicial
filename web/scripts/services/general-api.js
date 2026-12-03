// =========================================================================
//  SERVICIO DE API - HISTORIAL Y ARCHIVOS
// =========================================================================
// Llamadas a backend para historial y manejo de archivos

async function getHistorial() {
    return await eel.obtener_historial()();
}

async function openFile(ruta) {
    return await eel.abrir_archivo_os(ruta)();
}

async function listPDFs(nombreJuzgado) {
    return await eel.listar_archivos_pdf(nombreJuzgado)();
}

async function extractRadicados(rutaPDF) {
    return await eel.extraer_radicados(rutaPDF)();
}

async function startAutoBot(nombreJuzgado) {
    return await eel.iniciar_bot_autonomo(nombreJuzgado)();
}

async function startInitialDataLoad() {
    return await eel.start_initial_data_load()();
}
