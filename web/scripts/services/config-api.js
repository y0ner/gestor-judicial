// =========================================================================
//  SERVICIO DE API - CONFIGURACIÓN
// =========================================================================
// Llamadas a backend para cajas y estados

async function getBoxes(forceRefresh = false) {
    return await eel.obtener_cajas_disponibles(forceRefresh)();
}

async function addBox(nombre) {
    return await eel.crear_nueva_caja(nombre)();
}

async function getStates() {
    return await eel.obtener_tipos_de_estados()();
}

async function addState(nombre, color) {
    return await eel.crear_nuevo_estado(nombre, color)();
}

async function getConfig() {
    return await eel.get_config()();
}

async function saveConfig(config) {
    return await eel.save_config(config)();
}
