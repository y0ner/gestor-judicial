// =========================================================================
//  SERVICIO DE API - TAREAS
// =========================================================================
// Llamadas a backend para operaciones de tareas

async function getTareas(forceRefresh = false) {
    return await eel.obtener_tareas(forceRefresh)();
}

async function addTarea(texto) {
    return await eel.agregar_nueva_tarea(texto)();
}

async function updateTareaStatus(texto, nuevoEstado) {
    return await eel.actualizar_estado_tarea(texto, nuevoEstado)();
}

async function deleteTarea(texto) {
    return await eel.eliminar_tarea(texto)();
}
