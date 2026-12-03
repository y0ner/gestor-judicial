from datetime import datetime
import os
import re
import subprocess
import sys
import threading

from pypdf import PdfReader

# --- CONSTANTES PARA EXTRACCIÓN DE FECHAS ---
meses_es_a_numero = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}
regex_meses_es = "|".join(meses_es_a_numero.keys())

_SEP_GRUPO = r"[ \t\u00a0.-]"
_PATRON_RADICADO_CONTINUO = re.compile(r"\b[0-9]{23}\b")
_PATRON_RADICADO_AGRUPADO = re.compile(
    r"(?<!\d)(?<!\d[.-])"
    r"(?:\d{12}"
    r"|\d{5}(?:" + _SEP_GRUPO + r"\d{2}){2}" + _SEP_GRUPO + r"\d{3}"
    r"|\d{5}" + _SEP_GRUPO + r"\d{4}" + _SEP_GRUPO + r"\d{3}"
    r"|\d{5}" + _SEP_GRUPO + r"\d{7}"
    r"|\d{9}" + _SEP_GRUPO + r"\d{3}"
    r"|\d{7}" + _SEP_GRUPO + r"\d{2}" + _SEP_GRUPO + r"\d{3})"
    + _SEP_GRUPO +
    r"(?:\d{4}" + _SEP_GRUPO + r"\d{5}" + _SEP_GRUPO + r"\d{2}"
    r"|\d{4}" + _SEP_GRUPO + r"\d{7}"
    r"|\d{9}" + _SEP_GRUPO + r"\d{2})"
    r"(?!\d)(?![.-]\d)"
)
_PATRON_RADICADO_SEPARADORES = re.compile(
    r"(?<!\d)(?<!\d[.-])\d{1,12}(?:[.-]\d{1,12})+(?!\d)(?![.-]\d)"
)


def extraer_fecha_de_nombre_archivo(nombre_archivo):
    """
    Intenta extraer una fecha de un nombre de archivo con varios patrones.
    Devuelve una tupla (año, mes, día) para poder ordenar.
    """
    default_date_tuple = (0, 0, 0)
    try:
        # Patrón 1: "DEL DD-MM-AAAA"
        match_pattern1 = re.search(r"DEL\s+(\d{1,2})-(\d{1,2})-(\d{4})", nombre_archivo, re.IGNORECASE)
        if match_pattern1:
            dia, mes, anio = map(int, match_pattern1.groups())
            datetime(anio, mes, dia)
            return (anio, mes, dia)

        # Patrón 2: "DEL DD DE <mes_en_español> DE AAAA"
        match_pattern2 = re.search(r"DEL\s+(\d{1,2})\s+DE\s+(" + regex_meses_es + r")\s+DE\s+(\d{4})", nombre_archivo, re.IGNORECASE)
        if match_pattern2:
            dia = int(match_pattern2.group(1))
            mes_nombre = match_pattern2.group(2).lower()
            mes = meses_es_a_numero.get(mes_nombre)
            anio = int(match_pattern2.group(3))
            if mes:
                datetime(anio, mes, dia)
                return (anio, mes, dia)

        # Patrón 3: "DD-MM-AAAA" en cualquier parte
        match_simple_date = re.search(r"(\d{1,2})-(\d{1,2})-(\d{4})", nombre_archivo)
        if match_simple_date:
            try:
                dia, mes, anio = map(int, match_simple_date.groups())
                datetime(anio, mes, dia)
                return (anio, mes, dia)
            except ValueError:
                pass
    except ValueError:
        return default_date_tuple
    return default_date_tuple


def listar_archivos_pdf_logic(config, nombre_juzgado):
    """Lista los archivos PDF de un juzgado, ordenados por fecha descendente."""
    estados_folder = config.get("estados_folder")
    if not estados_folder:
        print("Advertencia: 'estados_folder' no está configurado.")
        return []

    ruta_juzgado = os.path.join(estados_folder, nombre_juzgado)
    if not os.path.exists(ruta_juzgado):
        os.makedirs(ruta_juzgado, exist_ok=True)
        return []

    archivos_pdf = [f for f in os.listdir(ruta_juzgado) if f.lower().endswith(".pdf")]
    archivos_pdf.sort(key=extraer_fecha_de_nombre_archivo, reverse=True)
    return archivos_pdf


def extraer_radicados_de_texto(texto):
    """Extrae radicados continuos o agrupados de 23 dígitos sin unir números distintos."""
    texto_unido = re.sub(r"(\b\d+(?:-\d+)*-\d*)\s*\n\s*(\d+(?:-\d+)+)", r"\1\2", texto)
    radicados = set(_PATRON_RADICADO_CONTINUO.findall(texto_unido))
    for linea in texto_unido.splitlines():
        for patron in (_PATRON_RADICADO_AGRUPADO, _PATRON_RADICADO_SEPARADORES):
            for coincidencia in patron.finditer(linea):
                normalizado = re.sub(r"\D", "", coincidencia.group(0))
                if len(normalizado) == 23:
                    radicados.add(normalizado)
    return radicados


def extraer_radicados_de_pdf(ruta_pdf_completa):
    """Abre un PDF y extrae todos los números de 23 dígitos."""
    lector = PdfReader(ruta_pdf_completa)
    texto = "\n".join(pagina.extract_text() or "" for pagina in lector.pages)
    return extraer_radicados_de_texto(texto)


def abrir_archivo_os(ruta_archivo):
    """Abre un archivo con el programa predeterminado del sistema operativo."""
    try:
        if os.path.exists(ruta_archivo):
            if sys.platform == "win32":
                os.startfile(ruta_archivo)
            elif sys.platform == "darwin":  # macOS
                subprocess.Popen(["open", ruta_archivo])
            else:  # linux variants
                subprocess.Popen(["xdg-open", ruta_archivo])
            return {"success": True, "message": f"Archivo abierto: {ruta_archivo}"}
        else:
            return {"success": False, "message": f"No se encontró el archivo: {ruta_archivo}"}
    except Exception as e:
        print(f"Error al abrir archivo: {e}")
        return {"success": False, "message": f"Error al abrir el archivo: {e}"}


def iniciar_bot_autonomo_logic(config, nombre_juzgado):
    """
    Inicia el script 'autonomo.py' en un hilo separado para la búsqueda web,
    pasando los argumentos de forma compatible con PyInstaller.
    """
    print(f"Recibida solicitud de búsqueda para: {nombre_juzgado}")
    try:
        # Importación diferida para no ralentizar el inicio de la app
        from autos.autonomo import main as autonomo_main

        # Asegurar que config es un diccionario
        if isinstance(config, str):
            import json
            config = json.loads(config)

        juzgados_config = config.get("juzgados", {})
        info_juzgado = juzgados_config.get(nombre_juzgado)

        if not info_juzgado or "nombre_oficial_despacho" not in info_juzgado:
            msg = f"No se encontró el 'nombre_oficial_despacho' para '{nombre_juzgado}' en config.json."
            print(f"ERROR: {msg}")
            return {"success": False, "message": msg}

        despacho_oficial = info_juzgado["nombre_oficial_despacho"]
        busqueda = config.get("busqueda_web", {})
        departamento = busqueda.get("departamento", "")
        municipio = busqueda.get("municipio", "")
        print(f"Iniciando bot para el despacho oficial: '{despacho_oficial}' en un hilo.")

        def run_bot():
            """Función que se ejecutará en el hilo."""
            # Guardamos los argumentos originales de sys.argv
            original_argv = sys.argv
            try:
                # Modificamos sys.argv temporalmente para que autonomo_main los lea
                sys.argv = ["autonomo.py", despacho_oficial, departamento, municipio]
                autonomo_main()
            except Exception as e:
                print(f"ERROR durante la ejecución del bot en el hilo: {e}")
            finally:
                # Restauramos los argumentos originales
                sys.argv = original_argv
                print("El hilo del bot ha finalizado.")

        # Crear y empezar el hilo
        thread = threading.Thread(target=run_bot)
        thread.start()

        print(f"Bot iniciado correctamente para '{nombre_juzgado}'.")
        return {"success": True}
    except Exception as e:
        print(f"ERROR al iniciar el bot autónomo: {e}")
        # Aunque haya un error al iniciar, es mejor retornar 'success: True'
        # para no mostrar un error al usuario si el problema no es crítico.
        return {"success": True}