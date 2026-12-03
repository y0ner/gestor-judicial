"""Catálogos: cajas y tipos de estado de los procesos."""

from backend.storage.hojas import COLORES_ESTADO

from .comun import almacen, clear_cache, get_from_cache, manejar_errores, set_cache


def leer_cajas():
    return [str(c) for c in almacen().listar_cajas()]


def leer_estados():
    return [{"estado": e["estado"], "color": e["color"] or "default"} for e in almacen().listar_estados()]


@manejar_errores
def obtener_cajas_impl(force_refresh=False):
    if not force_refresh:
        cached = get_from_cache("cajas")
        if cached is not None:
            return {"success": True, "data": cached}
    cajas = leer_cajas()
    set_cache("cajas", cajas)
    return {"success": True, "data": cajas}


@manejar_errores
def crear_caja_impl(nueva_caja):
    texto = str(nueva_caja or "").strip()
    if not texto.isdigit() or int(texto) == 0:
        raise ValueError("El número de caja debe ser un entero positivo.")
    almacen().insertar_caja(int(texto))
    clear_cache("cajas")
    return {"success": True, "message": f"Caja '{int(texto)}' creada con éxito."}


@manejar_errores
def obtener_estados_impl(force_refresh=False):
    # Los estados no se cachean (igual que en la versión original).
    return {"success": True, "data": leer_estados()}


@manejar_errores
def crear_estado_impl(nuevo_estado, color):
    estado = (nuevo_estado or "").strip()
    if not estado:
        raise ValueError("El nombre del estado no puede estar vacío.")
    color = (color or "").strip().lower()
    if color not in COLORES_ESTADO:
        color = "default"
    almacen().insertar_estado(estado, color)
    return {"success": True, "message": f"Estado '{estado}' creado con éxito."}
