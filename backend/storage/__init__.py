"""Capa de almacenamiento: elige SQLite local o Supabase según el .env.

* Sin ``.env`` (o sin ``SUPABASE_URL``): SQLite local en ``gestor.db`` con datos de demostración.
* Con ``SUPABASE_URL`` y ``SUPABASE_ANON_KEY`` en ``.env``: Supabase, con inicio de sesión.

``GESTOR_DB_PATH`` cambia la ruta del archivo SQLite (lo usan las pruebas).
``GESTOR_DEMO=0`` crea la base SQLite vacía, sin los datos de demostración (solo aplica a una
base nueva).
"""

import os
import threading

from .base import Almacen, CredencialesInvalidas, ErrorDeConexion, SesionRequerida
from . import hojas

_almacen = None
_candado = threading.Lock()


def cargar_env():
    """Carga el .env de la carpeta de datos si existe (no pisa variables ya definidas)."""
    from dotenv import load_dotenv

    from backend.utils.rutas import ruta_datos

    ruta = ruta_datos(".env")
    if os.path.exists(ruta):
        load_dotenv(ruta, override=False)


def crear_almacen():
    """Crea la implementación que corresponde a la configuración actual."""
    cargar_env()
    url = os.environ.get("SUPABASE_URL", "").strip()
    if url:
        clave = os.environ.get("SUPABASE_ANON_KEY", "").strip()
        if not clave:
            raise RuntimeError("El .env define SUPABASE_URL pero no SUPABASE_ANON_KEY.")
        from .supabase import SupabaseAlmacen

        return SupabaseAlmacen(url, clave)

    from backend.utils.rutas import ruta_datos

    from .sqlite import SqliteAlmacen

    ruta = os.environ.get("GESTOR_DB_PATH") or ruta_datos("gestor.db")
    sembrar = os.environ.get("GESTOR_DEMO", "1").strip() != "0"
    return SqliteAlmacen(ruta, sembrar=sembrar)


def get_almacen():
    """Instancia única del almacenamiento (se crea la primera vez que se pide)."""
    global _almacen
    with _candado:
        if _almacen is None:
            _almacen = crear_almacen()
        return _almacen


def set_almacen(almacen):
    """Reemplaza la instancia única (para pruebas)."""
    global _almacen
    with _candado:
        _almacen = almacen


__all__ = [
    "Almacen",
    "CredencialesInvalidas",
    "ErrorDeConexion",
    "SesionRequerida",
    "crear_almacen",
    "get_almacen",
    "hojas",
    "set_almacen",
]
