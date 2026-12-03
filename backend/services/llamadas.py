"""Registro de llamadas (hoja Llamadas)."""

from backend.storage.hojas import HOJA_LLAMADAS, LLAVE_ID

from .comun import (
    ahora,
    almacen,
    clave_cache_hoja,
    clear_cache,
    entero_o_none,
    manejar_errores,
)

CACHE_LLAMADAS = clave_cache_hoja(HOJA_LLAMADAS)


@manejar_errores
def registrar_llamada_impl(datos_proceso, detalles_llamada):
    """Registra una llamada con una copia de los datos del proceso en ese momento."""
    datos_proceso = datos_proceso or {}
    detalles = (detalles_llamada or "").strip()
    if not detalles:
        raise ValueError("Los detalles de la llamada no pueden estar vacíos.")
    proceso_id = datos_proceso.get(LLAVE_ID)
    campos = {
        "proceso_id": int(proceso_id) if str(proceso_id or "").isdigit() else None,
        "fecha_llamada": ahora(),
        "radicado": str(datos_proceso.get("RADICADO", "") or ""),
        "nombre": str(datos_proceso.get("NOMBRE", "") or ""),
        "tipo_proceso": str(datos_proceso.get("TIPO DE PROCESO", "") or ""),
        "numero": entero_o_none(datos_proceso.get("No."), "No."),
        "caja": entero_o_none(datos_proceso.get("CAJA"), "CAJA"),
        "detalles": detalles,
    }
    almacen().insertar_llamada(campos)
    clear_cache(CACHE_LLAMADAS)
    return {"success": True, "message": "Llamada registrada exitosamente."}


@manejar_errores
def actualizar_registro_llamada_impl(row_index, data):
    """Actualiza los detalles de una llamada; la fecha pasa a la de la edición."""
    campos = {"fecha_llamada": ahora()}
    if "DETALLES DE LA LLAMADA" in (data or {}):
        campos["detalles"] = str(data["DETALLES DE LA LLAMADA"] or "").strip()
    if not almacen().actualizar_llamada(int(row_index), campos):
        return {"success": False, "error": "general", "message": "No se encontró la llamada."}
    clear_cache(CACHE_LLAMADAS)
    return {"success": True, "message": "Registro de llamada actualizado."}


@manejar_errores
def eliminar_registro_llamada_impl(row_index):
    if not almacen().eliminar_llamada(int(row_index)):
        return {"success": False, "error": "general", "message": "No se encontró la llamada."}
    clear_cache(CACHE_LLAMADAS)
    return {"success": True, "message": "Registro de llamada eliminado."}
