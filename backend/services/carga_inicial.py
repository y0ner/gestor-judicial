"""Carga inicial: todos los datos que la interfaz guarda en su caché local al abrir."""

from backend.storage.hojas import HOJAS

from .catalogos import leer_cajas, leer_estados
from .comun import clave_cache_hoja, manejar_errores, set_cache
from .procesos import leer_hoja
from .tareas import leer_tareas


@manejar_errores
def obtener_datos_iniciales_batch_impl():
    """Devuelve {<hoja>: [...], "Tareas": [...], "cajas": [...], "estados": [...]}."""
    datos = {}
    for hoja in HOJAS:
        registros = leer_hoja(hoja)
        set_cache(clave_cache_hoja(hoja), registros)
        datos[hoja] = registros
    datos["Tareas"] = leer_tareas()
    set_cache("tareas", datos["Tareas"])
    datos["cajas"] = leer_cajas()
    set_cache("cajas", datos["cajas"])
    datos["estados"] = leer_estados()
    return {"success": True, "data": datos}
