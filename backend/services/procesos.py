"""Procesos: hojas Institucionales, Particulares, Poderes y Archivados (y la de Llamadas para leer)."""

from datetime import datetime

from backend.storage.hojas import (
    HOJA_LLAMADAS,
    HOJA_PODERES,
    HOJAS_PROCESOS,
    validar_hoja_de_procesos,
)

from .comun import (
    ahora,
    almacen,
    clave_cache_hoja,
    clear_cache,
    get_from_cache,
    llamada_a_registro,
    manejar_errores,
    ordenar_llamadas,
    ordenar_procesos,
    proceso_a_registro,
    registro_a_campos,
    set_cache,
)


def leer_hoja(hoja):
    """Registros de una hoja, listos para la interfaz (sin caché)."""
    if hoja == HOJA_LLAMADAS:
        return [llamada_a_registro(l) for l in ordenar_llamadas(almacen().listar_llamadas())]
    validar_hoja_de_procesos(hoja)
    registros = [proceso_a_registro(p, hoja) for p in almacen().listar_procesos(hoja)]
    return ordenar_procesos(registros)


@manejar_errores
def obtener_procesos(sheet_name, force_refresh=False):
    """Todos los registros de una hoja, con caché de 5 minutos."""
    cache_key = clave_cache_hoja(sheet_name)
    if not force_refresh:
        cached = get_from_cache(cache_key)
        if cached is not None:
            return {"success": True, "data": cached}
    registros = leer_hoja(sheet_name)
    set_cache(cache_key, registros)
    return {"success": True, "data": registros}


def _validar_unico(hoja, campos, excluir_id=None):
    """Radicado y ubicación (caja + número) no se repiten dentro de la misma hoja."""
    radicado = (campos.get("radicado") or "").strip()
    numero = campos.get("numero")
    caja = campos.get("caja")
    for p in almacen().listar_procesos(hoja):
        if excluir_id is not None and p["id"] == excluir_id:
            continue
        if radicado and (p.get("radicado") or "").strip() == radicado:
            raise ValueError(f"Ya existe un proceso con el radicado '{radicado}'.")
        if numero is not None and caja is not None and p.get("numero") == numero and p.get("caja") == caja:
            raise ValueError(f"La ubicación '{numero}' en caja '{caja}' ya está ocupada.")


@manejar_errores
def actualizar_proceso(sheet_name, row_index, data):
    """Actualiza un proceso y lo deja en ``sheet_name`` (así también se promueve un poder)."""
    validar_hoja_de_procesos(sheet_name)
    proceso_id = int(row_index)
    campos = registro_a_campos(data)
    _validar_unico(sheet_name, campos, excluir_id=proceso_id)
    campos["fecha_ultima"] = ahora()
    if not almacen().actualizar_proceso(proceso_id, sheet_name, campos):
        return {"success": False, "error": "general", "message": "No se encontró el proceso."}
    # Al promover un poder el proceso cambia de hoja: se limpian todas.
    _limpiar_caches_de_procesos()
    return {"success": True, "message": "Proceso actualizado con éxito."}


@manejar_errores
def agregar_proceso(sheet_name, data):
    """Agrega un proceso a la hoja."""
    validar_hoja_de_procesos(sheet_name)
    campos = registro_a_campos(data)
    if sheet_name != HOJA_PODERES:
        _validar_unico(sheet_name, campos)
    else:
        campos["id_poder"] = f"P-{int(datetime.now().timestamp() * 1000)}"
    campos["fecha_ultima"] = ahora()
    almacen().insertar_proceso(sheet_name, campos)
    clear_cache(clave_cache_hoja(sheet_name))
    return {"success": True, "message": "Proceso agregado con éxito."}


@manejar_errores
def eliminar_proceso(sheet_name, row_index):
    """Elimina un proceso de forma permanente."""
    if not almacen().eliminar_proceso(int(row_index)):
        return {"success": False, "error": "general", "message": "No se encontró el proceso."}
    clear_cache(clave_cache_hoja(sheet_name))
    return {"success": True, "message": "Proceso eliminado permanentemente."}


@manejar_errores
def mover_proceso(source_sheet, target_sheet, row_index):
    """Mueve un proceso de una hoja a otra (archivar y restaurar)."""
    validar_hoja_de_procesos(target_sheet)
    proceso_id = int(row_index)
    if not almacen().actualizar_proceso(proceso_id, target_sheet, {"fecha_ultima": ahora()}):
        return {"success": False, "message": f"No se encontró el proceso {proceso_id}."}
    clear_cache(clave_cache_hoja(source_sheet))
    clear_cache(clave_cache_hoja(target_sheet))
    return {"success": True, "message": f"Proceso movido a '{target_sheet}'."}


def _limpiar_caches_de_procesos():
    for hoja in HOJAS_PROCESOS:
        clear_cache(clave_cache_hoja(hoja))
