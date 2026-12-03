import os
import sys
import threading

import eel

from backend.storage import cargar_env
from backend.storage.hojas import HOJAS_ACTIVAS
from backend.utils import config_manager, database, file_handler
from backend.services import (
    obtener_procesos,
    actualizar_proceso,
    agregar_proceso,
    eliminar_proceso,
    mover_proceso,
    obtener_tareas_impl,
    agregar_tarea_impl,
    actualizar_estado_tarea_impl,
    eliminar_tarea_impl,
    registrar_llamada_impl,
    actualizar_registro_llamada_impl,
    eliminar_registro_llamada_impl,
    obtener_cajas_impl,
    crear_caja_impl,
    obtener_estados_impl,
    crear_estado_impl,
    obtener_datos_iniciales_batch_impl,
    estado_sesion_impl,
    iniciar_sesion_impl,
    cerrar_sesion_impl,
)


# --- CONFIGURACIÓN ---
# La lógica de carga ahora está en el módulo config_manager.
# La variable 'config' sigue siendo global para un acceso rápido.
# El .env se lee antes que config.json: puede traer GESTOR_ESTADOS_DIR, que se usa al crearlo.
cargar_env()
config = config_manager.load_config()


@eel.expose
def get_config():
    """Expone la configuración actual al frontend."""
    return config


@eel.expose
def save_config(new_config):
    """Recibe la nueva configuración desde el frontend, la guarda y actualiza la variable global."""
    global config
    config = new_config
    return config_manager.save_config_to_file(new_config)


@eel.expose
def select_folder():
    """Expone la función para seleccionar carpetas al frontend."""
    return config_manager.select_folder_dialog()


# --- ¡NUEVA FUNCIÓN! ---
@eel.expose
def select_file():
    """Expone la función para seleccionar archivos al frontend."""
    return config_manager.select_file_dialog()


# --- GESTIÓN DE HISTORIAL (Ahora delegada al módulo 'database') ---
@eel.expose
def obtener_historial():
    """Expone la función para obtener el historial al frontend."""
    return database.obtener_historial_db()


@eel.expose
def listar_archivos_pdf(nombre_juzgado):
    """Expone la función para listar los archivos PDF de un juzgado."""
    return file_handler.listar_archivos_pdf_logic(config, nombre_juzgado)


@eel.expose
def comparar_radicados_gui(nombre_juzgado, archivo_pdf):
    """Cruza los radicados de un PDF de estados con los procesos activos."""
    try:
        estados_folder = config.get("estados_folder")
        if not estados_folder:
            return {"error": "La carpeta de estados (PDFs) no ha sido configurada."}

        ruta_pdf_completa = os.path.join(estados_folder, nombre_juzgado, archivo_pdf)
        radicados_encontrados = file_handler.extraer_radicados_de_pdf(ruta_pdf_completa)

        # Radicados de las hojas de procesos activos.
        listado_maestro = set()

        for sheet_name in HOJAS_ACTIVAS:
            respuesta_procesos = obtener_procesos(sheet_name, force_refresh=False)
            if respuesta_procesos.get("success"):
                radicados_de_hoja = {
                    proceso.get("RADICADO", "").strip()
                    for proceso in respuesta_procesos["data"]
                    if proceso.get("RADICADO", "").strip()
                }
                listado_maestro.update(radicados_de_hoja)
            else:
                print(f"Advertencia: No se pudo cargar la hoja '{sheet_name}' para la comparación.")

        if not listado_maestro:
            return {
                "error": "No se pudieron obtener los radicados de los procesos activos."
            }
        if not radicados_encontrados:
            return {
                "coincidencias": [],
                "puede_automatizar": False,
            }

        coincidencias = radicados_encontrados & listado_maestro

        for r in coincidencias:
            database.guardar_coincidencia_db(r, nombre_juzgado, archivo_pdf)

        resultado = {
            "coincidencias": sorted(list(coincidencias)),
            "nombre_juzgado": nombre_juzgado,
            "url_juzgado": config.get("urls", {}).get(nombre_juzgado, ""),
            "puede_automatizar": True,
        }
        return resultado

    except Exception as e:
        print(f"Ocurrió un error en 'comparar_radicados_gui': {e}")
        return {"error": str(e)}


@eel.expose
def abrir_pdf(nombre_juzgado, archivo_pdf):
    """Expone la función para abrir un archivo PDF."""
    ruta_pdf = os.path.join(
        config.get("estados_folder", ""), nombre_juzgado, archivo_pdf
    )
    return file_handler.abrir_archivo_os(ruta_pdf)


@eel.expose
def iniciar_busqueda_automatica(nombre_juzgado):
    """Expone la función para iniciar el bot de búsqueda web."""
    return file_handler.iniciar_bot_autonomo_logic(config, nombre_juzgado)


# --- FUNCIONES DE PROCESOS ---
@eel.expose
def obtener_datos_google_sheets(sheet_name, force_refresh=False):
    return obtener_procesos(sheet_name, force_refresh)


@eel.expose
def actualizar_fila_google_sheets(sheet_name, row_index, data):
    def run_update():
        response = actualizar_proceso(sheet_name, int(row_index), data)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_update).start()


@eel.expose
def agregar_proceso_google_sheets(sheet_name, data):
    def run_add():
        response = agregar_proceso(sheet_name, data)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_add).start()


@eel.expose
def eliminar_proceso_google_sheets(sheet_name, row_index):
    def run_delete():
        response = eliminar_proceso(sheet_name, int(row_index))
        eel.operation_complete_callback(response)

    threading.Thread(target=run_delete).start()


@eel.expose
def mover_proceso_google_sheets(source_sheet_name, target_sheet_name, row_index):
    def run_move():
        response = mover_proceso(source_sheet_name, target_sheet_name, int(row_index))
        eel.operation_complete_callback(response)

    threading.Thread(target=run_move).start()


@eel.expose
def actualizar_registro_llamada(row_index, data):
    def run_update():
        response = actualizar_registro_llamada_impl(int(row_index), data)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_update).start()


@eel.expose
def eliminar_registro_llamada(row_index):
    def run_delete():
        response = eliminar_registro_llamada_impl(int(row_index))
        eel.operation_complete_callback(response)

    threading.Thread(target=run_delete).start()


# --- NUEVA FUNCIÓN DE CARGA POR LOTES ---
@eel.expose
def start_initial_data_load():
    """Inicia la carga de datos en un hilo separado para no bloquear la UI."""

    def run_in_thread():
        print("Hilo de carga de datos iniciado.")
        response = obtener_datos_iniciales_batch_impl()
        eel.initial_data_loaded_callback(response)
        print("Hilo de carga de datos finalizado. Callback enviado a JS.")

    threading.Thread(target=run_in_thread).start()


# --- FUNCIONES DE CAJAS ---
@eel.expose
def obtener_cajas_disponibles(force_refresh=False):
    return obtener_cajas_impl(force_refresh)


@eel.expose
def crear_nueva_caja(nueva_caja):
    def run_create():
        response = crear_caja_impl(nueva_caja)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_create).start()


# --- FUNCIONES DE ESTADOS DE PROCESO ---
@eel.expose
def obtener_tipos_de_estados():
    return obtener_estados_impl()


@eel.expose
def crear_nuevo_estado(nuevo_estado, color):
    def run_create():
        response = crear_estado_impl(nuevo_estado, color)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_create).start()


# --- FUNCIONES DE TAREAS ---
@eel.expose
def obtener_tareas(force_refresh=False):
    return obtener_tareas_impl(force_refresh)


@eel.expose
def agregar_nueva_tarea(texto_tarea):
    def run_add_task():
        response = agregar_tarea_impl(texto_tarea)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_add_task).start()


@eel.expose
def actualizar_estado_tarea(texto_tarea, nuevo_estado):
    def run_update_task():
        response = actualizar_estado_tarea_impl(texto_tarea, nuevo_estado)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_update_task).start()


@eel.expose
def eliminar_tarea(texto_tarea):
    def run_delete_task():
        response = eliminar_tarea_impl(texto_tarea)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_delete_task).start()


# --- ¡NUEVA FUNCIÓN PARA REGISTRAR LLAMADAS! ---
@eel.expose
def registrar_llamada(datos_proceso, detalles_llamada):
    def run_log_call():
        response = registrar_llamada_impl(datos_proceso, detalles_llamada)
        eel.operation_complete_callback(response)

    threading.Thread(target=run_log_call).start()


# --- SESIÓN (solo en modo Supabase; en modo local siempre está activa) ---
@eel.expose
def estado_sesion():
    return estado_sesion_impl()


@eel.expose
def iniciar_sesion(email, password):
    return iniciar_sesion_impl(email, password)


@eel.expose
def cerrar_sesion():
    return cerrar_sesion_impl()


# --- INICIO DE LA APLICACIÓN ---
def elegir_navegador():
    """Edge en Windows; en Linux, Chrome/Chromium (o Edge registrado como Chrome)."""
    forzado = os.environ.get("GESTOR_NAVEGADOR")
    if forzado:
        return None if forzado == "none" else forzado
    if sys.platform == "win32":
        return "edge"
    import shutil

    for name in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]:
        if shutil.which(name):
            return "chrome"
    edge_path = shutil.which("microsoft-edge") or shutil.which("microsoft-edge-stable")
    if edge_path:
        import eel.browsers

        eel.browsers._browser_paths["chrome"] = edge_path
        return "chrome"
    return "default"


if __name__ == "__main__":
    database.inicializar_db()
    eel.init("web")
    # GESTOR_NAVEGADOR=none y GESTOR_PUERTO=8765 sirven la app sin abrir ventana (capturas).
    eel.start(
        "index.html",
        mode=elegir_navegador(),
        size=(1400, 900),
        port=int(os.environ.get("GESTOR_PUERTO", "0")),
    )
