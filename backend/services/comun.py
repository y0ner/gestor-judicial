"""Piezas comunes de los servicios: caché en memoria, manejo de errores y conversión de registros.

Los servicios traducen entre la interfaz (columnas "No.", "CAJA"... y respuestas
``{success, data, message}``) y la capa de almacenamiento (``backend/storage``).
"""

from datetime import datetime, timedelta, timezone
from functools import wraps

from backend.storage import ErrorDeConexion, SesionRequerida, get_almacen
from backend.storage.hojas import (
    CAMPO_POR_COLUMNA,
    COLUMNAS_LLAMADA,
    COLUMNAS_PODER,
    COLUMNAS_PROCESO,
    HOJA_LLAMADAS,
    HOJA_PODERES,
    HOJAS,
    LLAVE_ID,
)

CACHE_DURATION_MINUTES = 5
FORMATO_FECHA = "%d/%m/%Y %H:%M:%S"

CACHE = {
    **{f"procesos_{hoja}": {"data": None, "time": None} for hoja in HOJAS},
    "tareas": {"data": None, "time": None},
    "cajas": {"data": None, "time": None},
}


def almacen():
    return get_almacen()


# --- Caché -----------------------------------------------------------------------------


def clear_cache(cache_key=None):
    """Limpia una entrada del caché o todo el caché."""
    if cache_key:
        if cache_key in CACHE:
            CACHE[cache_key]["data"] = None
    else:
        for key in CACHE:
            CACHE[key]["data"] = None


def is_cache_valid(cache_key):
    entrada = CACHE.get(cache_key)
    if not entrada or entrada["data"] is None or entrada["time"] is None:
        return False
    return datetime.now() - entrada["time"] < timedelta(minutes=CACHE_DURATION_MINUTES)


def get_from_cache(cache_key):
    if is_cache_valid(cache_key):
        return CACHE[cache_key]["data"]
    return None


def set_cache(cache_key, data):
    CACHE[cache_key]["data"] = data
    CACHE[cache_key]["time"] = datetime.now()


# --- Errores ---------------------------------------------------------------------------


def respuesta_error(error, message):
    return {"success": False, "error": error, "message": message}


def manejar_errores(func):
    """Convierte las excepciones en respuestas ``{success: False, error, message}``."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return respuesta_error("general", str(e))
        except SesionRequerida:
            return respuesta_error("sesion", "Inicia sesión para continuar.")
        except ErrorDeConexion as e:
            print(f"ERROR DE RED en {func.__name__}: {e}")
            return respuesta_error(
                "no_internet", "No se pudo conectar. Por favor, revisa tu conexión a internet."
            )
        except Exception as e:  # La interfaz debe recibir siempre una respuesta.
            print(f"ERROR INESPERADO en {func.__name__}: {e!r}")
            return respuesta_error("general", str(e))

    return wrapper


# --- Fechas ----------------------------------------------------------------------------


def ahora():
    """Fecha y hora actuales con zona horaria (UTC)."""
    return datetime.now(timezone.utc)


def formatear_fecha(valor):
    """datetime -> "dd/mm/aaaa hh:mm:ss" en la hora local del equipo; None -> ""."""
    if not valor:
        return ""
    if valor.tzinfo is None:
        valor = valor.replace(tzinfo=timezone.utc)
    return valor.astimezone().strftime(FORMATO_FECHA)


# --- Conversión entre columnas de la interfaz y campos de la base ----------------------


def _texto(valor):
    return "" if valor is None else str(valor)


def proceso_a_registro(proceso, hoja):
    """Dict de la base -> fila de la interfaz, con las columnas de la hoja en orden."""
    columnas = COLUMNAS_PODER if hoja == HOJA_PODERES else COLUMNAS_PROCESO
    registro = {}
    for columna in columnas:
        valor = proceso.get(CAMPO_POR_COLUMNA[columna])
        registro[columna] = formatear_fecha(valor) if columna == "FECHA ÚLT." else _texto(valor)
    registro[LLAVE_ID] = proceso["id"]
    return registro


def llamada_a_registro(llamada):
    registro = {}
    for columna in COLUMNAS_LLAMADA:
        valor = llamada.get(CAMPO_POR_COLUMNA[columna])
        registro[columna] = formatear_fecha(valor) if columna == "FECHA DE LLAMADA" else _texto(valor)
    registro[LLAVE_ID] = llamada["id"]
    return registro


def entero_o_none(valor, columna):
    """"12" -> 12, "" o None -> None. ValueError si no es un entero no negativo."""
    if valor is None:
        return None
    texto = str(valor).strip()
    if not texto:
        return None
    if not texto.isdigit():
        raise ValueError(f"El campo '{columna}' solo debe contener números enteros no negativos.")
    return int(texto)


def registro_a_campos(data):
    """Fila que envía la interfaz ({"No.": "3", "CAJA": "1"...}) -> campos de la base.

    Ignora las columnas desconocidas y las que calcula el servidor (fechas e id).
    """
    campos = {}
    for columna, valor in (data or {}).items():
        campo = CAMPO_POR_COLUMNA.get(columna)
        if not campo or campo in ("fecha_ultima", "fecha_llamada"):
            continue
        if campo in ("numero", "caja"):
            campos[campo] = entero_o_none(valor, columna)
        else:
            campos[campo] = _texto(valor).strip()
    return campos


def ordenar_procesos(registros):
    """Por caja y número, como en la hoja original; los que no tienen caja van al final."""

    def clave(r):
        try:
            return (int(r.get("CAJA") or ""), int(r.get("No.") or ""))
        except ValueError:
            return (float("inf"), float("inf"))

    return sorted(registros, key=clave)


def ordenar_llamadas(llamadas):
    """Llamadas de la más reciente a la más antigua (recibe dicts de la base)."""
    minimo = datetime.min.replace(tzinfo=timezone.utc)
    return sorted(llamadas, key=lambda l: l.get("fecha_llamada") or minimo, reverse=True)


def clave_cache_hoja(hoja):
    return f"procesos_{hoja}"


__all__ = [
    "CACHE",
    "HOJA_LLAMADAS",
    "ahora",
    "almacen",
    "clave_cache_hoja",
    "clear_cache",
    "entero_o_none",
    "formatear_fecha",
    "get_from_cache",
    "llamada_a_registro",
    "manejar_errores",
    "ordenar_llamadas",
    "ordenar_procesos",
    "proceso_a_registro",
    "registro_a_campos",
    "respuesta_error",
    "set_cache",
]
