"""Rutas de la aplicación, iguales en desarrollo y en el ejecutable de PyInstaller."""

import os
import sys


def get_base_dir():
    """Carpeta de los datos escribibles: la del .exe o la raíz del repositorio.

    Se puede cambiar con la variable de entorno GESTOR_DATA_DIR.
    """
    personalizada = os.environ.get("GESTOR_DATA_DIR")
    if personalizada:
        os.makedirs(personalizada, exist_ok=True)
        return personalizada
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_resource_dir():
    """Carpeta de los recursos de solo lectura (web/, semilla, PDF de demostración)."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def ruta_datos(*partes):
    return os.path.join(get_base_dir(), *partes)


def ruta_recurso(*partes):
    return os.path.join(get_resource_dir(), *partes)
