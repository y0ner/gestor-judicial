"""Configuración de la app (config.json en la carpeta de datos)."""

import json
import os
import sys

from .rutas import ruta_datos, ruta_recurso

CONFIG_FILE = ruta_datos("config.json")

# Juzgados de la demostración: coinciden con las carpetas de demo/estados/.
JUZGADOS_DEMO = {
    "Juzgado 01 Civil Municipal": {
        "url_legacy": "https://publicacionesprocesales.ramajudicial.gov.co/",
        "nombre_oficial_despacho": "JUZGADO 001 CIVIL MUNICIPAL",
    },
    "Juzgado 02 de Familia": {
        "url_legacy": "https://publicacionesprocesales.ramajudicial.gov.co/",
        "nombre_oficial_despacho": "JUZGADO 002 DE FAMILIA DEL CIRCUITO",
    },
}


def carpeta_estados_por_defecto():
    """GESTOR_ESTADOS_DIR, o los PDF de demostración incluidos en la app."""
    return os.environ.get("GESTOR_ESTADOS_DIR") or ruta_recurso("demo", "estados")


def create_default_config():
    """Crea config.json con valores de demostración si no existe."""
    print(f"INFO: Creando archivo de configuración por defecto en: {CONFIG_FILE}")
    default_config_data = {
        "estados_folder": carpeta_estados_por_defecto(),
        # Departamento y municipio que el bot elige en el portal de publicaciones procesales.
        "busqueda_web": {"departamento": "", "municipio": ""},
        "juzgados": JUZGADOS_DEMO,
    }
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(default_config_data, f, indent=4, ensure_ascii=False)
    except OSError as e:
        print(f"ERROR: No se pudo crear el archivo de configuración por defecto. {e}")
    return default_config_data


def expand_path_with_username(path):
    """Expande ~, variables de entorno y %username% (que PyInstaller no siempre expande)."""
    if not path:
        return path

    path = path.replace("\\", "/")

    # En Linux o macOS, una ruta de Windows "C:/Users/<usuario>/..." pasa a la carpeta personal.
    if not sys.platform.startswith("win"):
        if path.lower().startswith("c:/users/"):
            parts = path.split("/")
            user_home = os.path.expanduser("~").replace("\\", "/")
            if len(parts) > 2:
                path = user_home + "/" + "/".join(parts[3:])
        if path.startswith("~"):
            path = os.path.expanduser(path)

    expanded_path = os.path.expandvars(path)

    if "%username%" in expanded_path.lower():
        username = os.path.basename(os.path.expanduser("~").replace("\\", "/"))
        expanded_path = expanded_path.replace("%username%", username).replace("%USERNAME%", username)

    return expanded_path


def load_config():
    """Carga config.json; si no existe, lo crea con los valores de demostración."""
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            loaded_config = json.load(f)
    except FileNotFoundError:
        loaded_config = create_default_config()
    except json.JSONDecodeError:
        print("ERROR: El archivo 'config.json' está mal formado y no se pudo leer.")
        return {}

    if loaded_config.get("estados_folder"):
        loaded_config["estados_folder"] = expand_path_with_username(loaded_config["estados_folder"])

    return loaded_config


def save_config_to_file(new_config):
    """Guarda la configuración en config.json."""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(new_config, f, indent=4, ensure_ascii=False)
    return {"success": True, "message": "Configuración guardada."}


def select_folder_dialog():
    """Abre un diálogo para seleccionar una carpeta."""
    from tkinter import Tk, filedialog

    root = Tk()
    root.withdraw()
    root.wm_attributes("-topmost", 1)
    folder_path = filedialog.askdirectory(title="Seleccione una carpeta")
    root.destroy()
    return folder_path


def select_file_dialog():
    """Abre un diálogo para seleccionar un archivo .txt."""
    from tkinter import Tk, filedialog

    root = Tk()
    root.withdraw()
    root.wm_attributes("-topmost", 1)
    file_types = [("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")]
    file_path = filedialog.askopenfilename(
        title="Seleccione el archivo de Listado Maestro", filetypes=file_types
    )
    root.destroy()
    return file_path
