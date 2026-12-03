import time
import undetected_chromedriver as uc
import sys
import subprocess
import re
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def get_chrome_version():
    """Detecta la versión mayor de Chrome instalada en Windows."""
    try:
        result = subprocess.run(
            ['reg', 'query', r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon', '/v', 'version'],
            capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0:
            match = re.search(r'(\d+)\.', result.stdout)
            if match:
                return int(match.group(1))
    except Exception as e:
        print(f"No se pudo detectar versión de Chrome: {e}")
    return None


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
        for f in iframes:
            try:
                driver.switch_to.frame(f)
                if explorar():
                    return True
                driver.switch_to.parent_frame()
            except:
                driver.switch_to.parent_frame()
        return False

    driver.switch_to.default_content()
    return explorar()

def ejecutar_busqueda_completa(driver, despacho_a_buscar, departamento, municipio):
    """
    Realiza una secuencia de selecciones:
    1. Scroll hacia la mitad de la página
    2. Departamento y 3. Municipio: los de config.json ("busqueda_web").
    4. Despacho: El que se pasa como argumento.
    5. Clic en BUSCAR
    """
    print("=" * 60)
    print("🎯 Ejecutando búsqueda completa de juzgado...")
    print("=" * 60)

    try:
        # --- PASO 0: Hacer scroll hacia la mitad de la página ---
        print("   ⏳ Paso 0: Haciendo scroll hacia la mitad de la página...")
        driver.execute_script("window.scrollBy(0, window.innerHeight / 2);")
        time.sleep(1)
        print("   ✔ Scroll completado.")

        # --- PASO 1: Seleccionar Departamento ---
        print(f"   ⏳ Paso 1: Seleccionando Departamento '{departamento}'...")
        xpath_desplegable_dpto = "(//span[contains(@class, 'select2-selection--single')])[1]"
        desplegable_dpto = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_desplegable_dpto)))
        desplegable_dpto.click()

        xpath_opcion_dpto = f"//li[contains(@class, 'select2-results__option') and text()='{departamento}']"
        opcion_dpto = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_opcion_dpto)))
        opcion_dpto.click()
        print("   ✔ Departamento seleccionado.")
        time.sleep(1)

        # --- PASO 2: Seleccionar Municipio ---
        print(f"   ⏳ Paso 2: Seleccionando Municipio '{municipio}'...")
        xpath_desplegable_municipio = "(//span[contains(@class, 'select2-selection--single')])[2]"
        desplegable_municipio = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_desplegable_municipio)))
        desplegable_municipio.click()

        xpath_opcion_municipio = f"//li[contains(@class, 'select2-results__option') and text()='{municipio}']"
        opcion_municipio = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_opcion_municipio)))
        opcion_municipio.click()
        print("   ✔ Municipio seleccionado.")
        time.sleep(1)

        # --- PASO 3: Seleccionar Despacho Judicial ---
        print("   ⏳ Paso 3: Seleccionando Despacho Judicial...")
        xpath_desplegable_despacho = "(//span[contains(@class, 'select2-selection--single')])[5]"
        desplegable_despacho = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_desplegable_despacho)))
        desplegable_despacho.click()

        xpath_opcion_despacho = f"//li[contains(@class, 'select2-results__option') and text()='{despacho_a_buscar}']"
        opcion_despacho = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xpath_opcion_despacho)))
        opcion_despacho.click()
        print("   ✔ Despacho seleccionado.")

        # --- PASO 4: Hacer clic en el botón BUSCAR ---
        print("   ⏳ Paso 4: Haciendo clic en 'Buscar'...")
        boton_buscar = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "buscar")))
        boton_buscar.click()
        print("   ✔ Clic en 'Buscar' realizado.")

        print("=" * 60)
        print("✅ Secuencia de búsqueda completada con éxito.")
        print("=" * 60)
        print("⏰ Esperando que los resultados se carguen en el navegador...")
        time.sleep(3)

    except TimeoutException:
        print("   ❌ ERROR: No se pudo encontrar un elemento en el tiempo esperado.")
        raise
    except Exception as e:
        print(f"   ❌ ERROR inesperado durante la ejecución de la secuencia: {e}")
        raise

def mostrar_notificacion(titulo, mensaje):
    """Muestra una notificación de escritorio en Windows."""
    try:
        ps_script = f"""
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
        $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
        $textNodes = $template.GetElementsByTagName("text")
        $textNodes.Item(0).AppendChild($template.CreateTextNode("{titulo}")) > $null
        $textNodes.Item(1).AppendChild($template.CreateTextNode("{mensaje}")) > $null
        $notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Gestor Judicial")
        $notification = [Windows.UI.Notifications.ToastNotification]::new($template)
        $notifier.Show($notification)
        """
        subprocess.run(["powershell", "-Command", ps_script], creationflags=subprocess.CREATE_NO_WINDOW)
    except Exception as e:
        print(f"No se pudo enviar la notificación: {e}")

def main():
    """Función principal para buscar en Rama Judicial."""
    if len(sys.argv) < 2:
        print("ERROR: No se proporcionó el nombre del despacho judicial a buscar.")
        print("Uso: python autonomo.py \"NOMBRE COMPLETO DEL DESPACHO\"")
        mostrar_notificacion("Error", "No se especificó despacho a buscar")
        return

    despacho_objetivo = sys.argv[1]
    
    # Notificación de inicio
    print("\n" + "=" * 60)
    print("🚀 INICIANDO AUTÓNOMO...")
    print("=" * 60)
    mostrar_notificacion("🚀 Autónomo Iniciado", f"Buscando: {despacho_objetivo}")
    
    print(f"Bot configurado para buscar el despacho: '{despacho_objetivo}'")
    print("Abriendo navegador con el sitio de búsqueda...")

    driver = None
    try:
        # Detectar versión de Chrome automáticamente
        chrome_version = get_chrome_version()
        if chrome_version:
            print(f"INFO: Detectada versión de Chrome: {chrome_version}")
            # Crear driver con la versión específica de Chrome detectada
            driver = uc.Chrome(use_subprocess=True, version_main=chrome_version)
        else:
            print("INFO: No se detectó versión de Chrome, usando auto-detección...")
            driver = uc.Chrome(use_subprocess=True)
        
        driver.maximize_window()
        
        url = "https://publicacionesprocesales.ramajudicial.gov.co/"
        print(f"Navegando a: {url}")
        driver.get(url)
        print("✔ Página cargada")

        print("Buscando el iframe correcto...")
        if buscar_iframe_correcto(driver):
            print("✔ Iframe correcto encontrado.")
            departamento = sys.argv[2] if len(sys.argv) > 2 else ""
            municipio = sys.argv[3] if len(sys.argv) > 3 else ""
            ejecutar_busqueda_completa(driver, despacho_objetivo, departamento, municipio)
        else:
            print("❌ No se pudo encontrar el iframe interactivo principal.")
            mostrar_notificacion("Error", "No se encontró el iframe interactivo")
            driver.quit()
            return

        print("\n" + "=" * 60)
        print("✅ BÚSQUEDA COMPLETADA")
        print("=" * 60)
        print("Los resultados están listos en el navegador.")
        print("El navegador permanecerá abierto para tu uso.")
        print("=" * 60)
        
        # Enviar notificación
        mostrar_notificacion("✅ Búsqueda Completada", f"Resultados listos para: {despacho_objetivo}")
        
        print("\n✔ Notificación enviada al usuario.")
        print("✔ Navegador abierto con resultados.")
        print("✔ El proceso sigue vivo mientras el navegador esté abierto.")
        print("✔ Cierra el navegador para terminar el proceso.\n")
        
        # Esperar a que el usuario cierre el navegador
        # Verifica si el proceso de Chrome sigue activo
        while True:
            try:
                # Si el driver está disponible, el navegador sigue abierto
                driver.window_handles
                time.sleep(0.5)
            except Exception:
                # Cuando el navegador se cierra, lanza excepción
                print("\n✔ Navegador cerrado. Terminando proceso...")
                break
        
    except Exception as e:
        print(f"❌ ERROR CRÍTICO: {e}")
        mostrar_notificacion("❌ Error en Búsqueda", str(e))
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    main()