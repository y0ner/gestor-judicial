# =========================================================================
#  UTILIDADES BACKEND
# =========================================================================
# Exporta funciones de utilidad (base de datos, configuración, archivos)

from .database import (
    inicializar_db,
    guardar_coincidencia_db,
    obtener_historial_db,
)
from .rutas import get_base_dir, get_resource_dir

from .config_manager import (
    load_config,
    save_config_to_file,
    select_folder_dialog,
    select_file_dialog,
    CONFIG_FILE,
)

from .file_handler import (
    listar_archivos_pdf_logic,
    extraer_radicados_de_pdf,
    abrir_archivo_os,
    iniciar_bot_autonomo_logic,
    extraer_fecha_de_nombre_archivo,
)

__all__ = [
    # Database
    "inicializar_db",
    "guardar_coincidencia_db",
    "obtener_historial_db",
    "get_base_dir",
    "get_resource_dir",
    # Config Manager
    "load_config",
    "save_config_to_file",
    "select_folder_dialog",
    "select_file_dialog",
    "CONFIG_FILE",
    # File Handler
    "listar_archivos_pdf_logic",
    "extraer_radicados_de_pdf",
    "abrir_archivo_os",
    "iniciar_bot_autonomo_logic",
    "extraer_fecha_de_nombre_archivo",
]
