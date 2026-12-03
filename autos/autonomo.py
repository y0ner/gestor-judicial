"""Automatización del portal de publicaciones procesales con Selenium estándar."""

import shutil
import subprocess
import sys
import time

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL_PORTAL = "https://publicacionesprocesales.ramajudicial.gov.co/"
MENSAJE_CONFIGURAR_UBICACION = "Configura departamento y municipio en config.json"


def construir_literal_xpath(texto):
    """Devuelve un literal XPath seguro escapando comillas simples con concat()."""
    texto = str(texto)
    if "'" not in texto:
        return f"'{texto}'"

    partes = texto.split("'")
    argumentos = []
    for indice, parte in enumerate(partes):
        if parte:
            argumentos.append(f"'{parte}'")
        if indice < len(partes) - 1:
            argumentos.append('"\'"')
    if len(argumentos) == 1:
        argumentos.append("''")
    return f"concat({', '.join(argumentos)})"


def construir_xpath_opcion(texto):
    """Construye el XPath de una opción de Select2 escapando comillas."""
    literal = construir_literal_xpath(texto)
    return f"//li[contains(@class, 'select2-results__option') and text()={literal}]"


def escapar_powershell(texto):
    """Prepara texto para usarse entre comillas simples en PowerShell."""
    limpio = str(texto).replace("\r", " ").replace("\n", " ")
    return limpio.replace("'", "''")


def construir_script_toast_windows(titulo, mensaje):
    """Construye el script de PowerShell para mostrar una notificación toast."""
    titulo_seguro = escapar_powershell(titulo)
    mensaje_seguro = escapar_powershell(mensaje)
    return f"""
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
    $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
    $textNodes = $template.GetElementsByTagName("text")
    $textNodes.Item(0).AppendChild($template.CreateTextNode('{titulo_seguro}')) > $null
    $textNodes.Item(1).AppendChild($template.CreateTextNode('{mensaje_seguro}')) > $null
    $notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Gestor Judicial')
    $notification = [Windows.UI.Notifications.ToastNotification]::new($template)
    $notifier.Show($notification)
    """


def parsear_argumentos(argv=None):
    """Extrae (despacho, departamento, municipio) desde sys.argv[1:4]."""
    args = (sys.argv if argv is None else argv)[1:4]
    despacho = args[0].strip() if len(args) > 0 and args[0] else ""
    departamento = args[1].strip() if len(args) > 1 and args[1] else ""
    municipio = args[2].strip() if len(args) > 2 and args[2] else ""
    return despacho, departamento, municipio


def tiene_ubicacion_completa(departamento, municipio):
    """Indica si departamento y municipio tienen contenido útil."""
    return bool(departamento and departamento.strip() and municipio and municipio.strip())


def crear_opciones_chrome():
    """Opciones estándar para abrir Chrome mediante Selenium Manager."""
    return webdriver.ChromeOptions()


def buscar_iframe_correcto(driver):
    """
    Explora iframes recursivamente hasta encontrar uno que contenga
    elementos interactivos reales (inputs, selects, botones, select2).
    """
    elementos_objetivo = "input, select, button, span.select2-selection__arrow"

    def explorar():
        if driver.find_elements(By.CSS_SELECTOR, elementos_objetivo):
            return True
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        for frame in iframes:
            try:
                driver.switch_to.frame(frame)
                if explorar():
                    return True
                driver.switch_to.parent_frame()
            except Exception as e:
                print(f"Advertencia al explorar iframe: {e}")
                driver.switch_to.parent_frame()
        return False

    driver.switch_to.default_content()
    return explorar()


def _seleccionar_select2(driver, indice_desplegable, texto_opcion):
    """Abre un desplegable Select2 por índice (1-based) y elige la opción dada."""
    xpath_desplegable = f"(//span[contains(@class, 'select2-selection--single')])[{indice_desplegable}]"
    desplegable = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, xpath_desplegable))
    )
    desplegable.click()

    xpath_opcion = construir_xpath_opcion(texto_opcion)
    opcion = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, xpath_opcion))
    )
    opcion.click()


def ejecutar_busqueda_completa(driver, despacho_a_buscar, departamento, municipio):
    """
    Realiza una secuencia de selecciones:
    1. Scroll hacia la mitad de la página
    2. Departamento y 3. Municipio (si están configurados)
    4. Despacho judicial y clic en BUSCAR
    """
    print("=" * 60)
    print("Ejecutando búsqueda de juzgado...")
    print("=" * 60)

    try:
        print("   Paso 0: Haciendo scroll hacia la mitad de la página...")
        driver.execute_script("window.scrollBy(0, window.innerHeight / 2);")
        time.sleep(1)
        print("   Scroll completado.")

        if not tiene_ubicacion_completa(departamento, municipio):
            print(f"   AVISO: {MENSAJE_CONFIGURAR_UBICACION}")
            return False

        print(f"   Paso 1: Seleccionando Departamento '{departamento}'...")
        _seleccionar_select2(driver, 1, departamento)
        print("   Departamento seleccionado.")
        time.sleep(1)

        print(f"   Paso 2: Seleccionando Municipio '{municipio}'...")
        _seleccionar_select2(driver, 2, municipio)
        print("   Municipio seleccionado.")
        time.sleep(1)

        print("   Paso 3: Seleccionando Despacho Judicial...")
        _seleccionar_select2(driver, 5, despacho_a_buscar)
        print("   Despacho seleccionado.")

        print("   Paso 4: Haciendo clic en 'Buscar'...")
        boton_buscar = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "buscar"))
        )
        boton_buscar.click()
        print("   Clic en 'Buscar' realizado.")

        print("=" * 60)
        print("Secuencia de búsqueda completada con éxito.")
        print("=" * 60)
        print("Esperando que los resultados se carguen en el navegador...")
        time.sleep(3)
        return True

    except TimeoutException:
        print("   ERROR: No se pudo encontrar un elemento en el tiempo esperado.")
        raise
    except Exception as e:
        print(f"   ERROR inesperado durante la ejecución de la secuencia: {e}")
        raise


def mostrar_notificacion(titulo, mensaje):
    """Muestra una notificación de escritorio según el sistema operativo."""
    if sys.platform == "win32":
        try:
            ps_script = construir_script_toast_windows(titulo, mensaje)
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                creationflags=creationflags,
                check=False,
            )
        except Exception as e:
            print(f"No se pudo enviar la notificación: {e}")
        return

    notify_send = shutil.which("notify-send")
    if notify_send:
        try:
            resultado = subprocess.run([notify_send, str(titulo), str(mensaje)], check=False)
            if resultado.returncode == 0:
                return
        except Exception as e:
            print(f"No se pudo enviar la notificación con notify-send: {e}")

    print(f"{titulo}: {mensaje}")


def main():
    """Función principal para buscar en el portal de publicaciones procesales."""
    despacho_objetivo, departamento, municipio = parsear_argumentos()
    if not despacho_objetivo:
        print("ERROR: No se proporcionó el nombre del despacho judicial a buscar.")
        print('Uso: python autonomo.py "NOMBRE COMPLETO DEL DESPACHO" [DEPARTAMENTO] [MUNICIPIO]')
        mostrar_notificacion("Error", "No se especificó despacho a buscar")
        return

    ubicacion_completa = tiene_ubicacion_completa(departamento, municipio)

    print("\n" + "=" * 60)
    print("INICIANDO AUTÓNOMO...")
    print("=" * 60)
    mostrar_notificacion("Autónomo Iniciado", f"Buscando: {despacho_objetivo}")

    if not ubicacion_completa:
        print(f"ADVERTENCIA: {MENSAJE_CONFIGURAR_UBICACION}")
        mostrar_notificacion("Configuración incompleta", MENSAJE_CONFIGURAR_UBICACION)

    print(f"Bot configurado para buscar el despacho: '{despacho_objetivo}'")
    print("Abriendo navegador con el sitio de búsqueda...")

    driver = None
    try:
        driver = webdriver.Chrome(options=crear_opciones_chrome())
        driver.maximize_window()

        print(f"Navegando a: {URL_PORTAL}")
        driver.get(URL_PORTAL)
        print("Página cargada.")

        print("Buscando el iframe correcto...")
        if buscar_iframe_correcto(driver):
            print("Iframe correcto encontrado.")
            busqueda_ejecutada = ejecutar_busqueda_completa(
                driver, despacho_objetivo, departamento, municipio
            )
        else:
            print("No se pudo encontrar el iframe interactivo principal.")
            mostrar_notificacion("Error", "No se encontró el iframe interactivo")
            driver.quit()
            return

        if busqueda_ejecutada:
            print("\n" + "=" * 60)
            print("BÚSQUEDA COMPLETADA")
            print("=" * 60)
            print("Los resultados están listos en el navegador.")
            print("El navegador permanecerá abierto para tu uso.")
            print("=" * 60)
            mostrar_notificacion("Búsqueda Completada", f"Resultados listos para: {despacho_objetivo}")
        else:
            print("Portal abierto. Completa departamento y municipio manualmente para buscar.")

        print("\nNavegador abierto. Cierra el navegador para terminar el proceso.\n")
        while True:
            try:
                driver.window_handles
                time.sleep(0.5)
            except Exception:
                print("\nNavegador cerrado. Terminando proceso...")
                break

    except Exception as e:
        print(f"ERROR CRÍTICO: {e}")
        mostrar_notificacion("Error en Búsqueda", str(e))
    finally:
        if driver:
            try:
                driver.quit()
            except Exception as e:
                print(f"Advertencia al cerrar el navegador: {e}")


if __name__ == "__main__":
    main()
