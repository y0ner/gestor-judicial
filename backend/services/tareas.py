"""Tareas. La interfaz identifica cada tarea por su texto (como en la versión original)."""

from backend.storage.hojas import TAREA_COMPLETADA, TAREA_PENDIENTE

from .comun import almacen, clear_cache, get_from_cache, manejar_errores, set_cache

ESTADOS_TAREA = (TAREA_PENDIENTE, TAREA_COMPLETADA)


def leer_tareas():
    return [{"Tarea": t["texto"], "Estado": t["estado"]} for t in almacen().listar_tareas()]


@manejar_errores
def obtener_tareas_impl(force_refresh=False):
    if not force_refresh:
        cached = get_from_cache("tareas")
        if cached is not None:
            return {"success": True, "data": cached}
    tareas = leer_tareas()
    set_cache("tareas", tareas)
    return {"success": True, "data": tareas}


@manejar_errores
def agregar_tarea_impl(texto_tarea):
    texto = (texto_tarea or "").strip()
    if not texto:
        raise ValueError("La tarea no puede estar vacía.")
    almacen().insertar_tarea(texto, TAREA_PENDIENTE)
    clear_cache("tareas")
    return {"success": True, "message": "Tarea agregada."}


@manejar_errores
def actualizar_estado_tarea_impl(texto_tarea, nuevo_estado):
    if nuevo_estado not in ESTADOS_TAREA:
        raise ValueError(f"Estado de tarea no válido: '{nuevo_estado}'.")
    if not almacen().actualizar_estado_tarea(texto_tarea, nuevo_estado):
        return {"success": False, "message": "Tarea no encontrada."}
    clear_cache("tareas")
    return {"success": True, "message": "Tarea actualizada."}


@manejar_errores
def eliminar_tarea_impl(texto_tarea):
    if not almacen().eliminar_tarea(texto_tarea):
        return {"success": False, "message": "Tarea no encontrada."}
    clear_cache("tareas")
    return {"success": True, "message": "Tarea eliminada."}
