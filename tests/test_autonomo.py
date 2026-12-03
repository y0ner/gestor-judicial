"""Pruebas unitarias para autos.autonomo."""

import shutil
import subprocess
import sys

from autos import autonomo


def test_construir_xpath_opcion_sin_comillas():
    assert autonomo.construir_xpath_opcion("ANTIOQUIA") == (
        "//li[contains(@class, 'select2-results__option') and text()='ANTIOQUIA']"
    )


def test_construir_xpath_opcion_con_comillas_simples_usa_concat():
    xpath = autonomo.construir_xpath_opcion("San Juan d'Or")
    assert "concat('San Juan d', \"'\", 'Or')" in xpath
    assert xpath == (
        "//li[contains(@class, 'select2-results__option') and "
        "text()=concat('San Juan d', \"'\", 'Or')]"
    )

    solo_comilla = autonomo.construir_xpath_opcion("'")
    assert "concat(" in solo_comilla


def test_main_sin_argumentos_no_abre_navegador(monkeypatch):
    llamadas_chrome = []
    notificaciones = []

    monkeypatch.setattr(sys, "argv", ["autonomo.py"])
    monkeypatch.setattr(
        autonomo.webdriver,
        "Chrome",
        lambda *a, **kw: llamadas_chrome.append((a, kw)),
    )
    monkeypatch.setattr(
        autonomo,
        "mostrar_notificacion",
        lambda titulo, mensaje: notificaciones.append((titulo, mensaje)),
    )

    autonomo.main()

    assert llamadas_chrome == []
    assert len(notificaciones) == 1
    assert "despacho" in notificaciones[0][1].lower()


def test_main_sin_departamento_ni_municipio_avisa_y_no_selecciona(monkeypatch, capsys):
    class DriverFalso:
        def __init__(self, options=None):
            self.options = options
            self.url_abierta = None
            self.scripts = []
            self.cerrado = False

        def maximize_window(self):
            return None

        def get(self, url):
            self.url_abierta = url

        def execute_script(self, script):
            self.scripts.append(script)

        @property
        def window_handles(self):
            raise RuntimeError("Navegador cerrado por el usuario")

        def quit(self):
            self.cerrado = True

    instancias = []
    notificaciones = []
    selecciones = []

    def fake_chrome(options=None):
        driver = DriverFalso(options=options)
        instancias.append(driver)
        return driver

    monkeypatch.setattr(
        sys, "argv", ["autonomo.py", "JUZGADO 001 CIVIL MUNICIPAL", "", ""]
    )
    monkeypatch.setattr(autonomo.webdriver, "Chrome", fake_chrome)
    monkeypatch.setattr(autonomo, "buscar_iframe_correcto", lambda driver: True)
    monkeypatch.setattr(
        autonomo,
        "_seleccionar_select2",
        lambda *args, **kwargs: selecciones.append(args),
    )
    monkeypatch.setattr(autonomo.time, "sleep", lambda _s: None)
    monkeypatch.setattr(
        autonomo,
        "mostrar_notificacion",
        lambda titulo, mensaje: notificaciones.append((titulo, mensaje)),
    )

    autonomo.main()

    salida = capsys.readouterr().out
    assert len(instancias) == 1
    assert instancias[0].url_abierta == autonomo.URL_PORTAL
    assert instancias[0].cerrado is True
    assert selecciones == []
    assert autonomo.MENSAJE_CONFIGURAR_UBICACION in salida
    assert any(
        autonomo.MENSAJE_CONFIGURAR_UBICACION in msg for _, msg in notificaciones
    )


def test_mostrar_notificacion_multiplataforma(monkeypatch, capsys):
    ejecuciones = []

    class ResultadoFalso:
        returncode = 0

    def fake_run(cmd, **kwargs):
        ejecuciones.append((cmd, kwargs))
        return ResultadoFalso()

    monkeypatch.setattr(subprocess, "run", fake_run)

    # Windows: ejecuta PowerShell con comillas escapadas.
    monkeypatch.setattr(sys, "platform", "win32")
    autonomo.mostrar_notificacion('Aviso "importante"', "Juzgado d'Or")
    cmd_win, _ = ejecuciones[-1]
    assert cmd_win[0] == "powershell"
    script_ps = cmd_win[-1]
    assert 'Aviso "importante"' in script_ps
    assert "Juzgado d''Or" in script_ps

    # Linux con notify-send disponible.
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(shutil, "which", lambda nombre: "/usr/bin/notify-send")
    autonomo.mostrar_notificacion("Titulo", "Mensaje")
    cmd_linux, _ = ejecuciones[-1]
    assert cmd_linux == ["/usr/bin/notify-send", "Titulo", "Mensaje"]

    # Linux sin notify-send: imprime en consola.
    monkeypatch.setattr(shutil, "which", lambda nombre: None)
    autonomo.mostrar_notificacion("Titulo", "Mensaje consola")
    assert "Titulo: Mensaje consola" in capsys.readouterr().out


def test_ejecutar_busqueda_completa_con_ubicacion_selecciona_tres_listas(monkeypatch):
    seleccionados = []
    clics_buscar = []
    scripts = []

    class BotonFalso:
        def click(self):
            clics_buscar.append("buscar")

    class WaitFalso:
        def __init__(self, driver, timeout):
            self.driver = driver
            self.timeout = timeout

        def until(self, condicion):
            return BotonFalso()

    class DriverFalso:
        def execute_script(self, script):
            scripts.append(script)

    monkeypatch.setattr(autonomo.time, "sleep", lambda _s: None)
    monkeypatch.setattr(
        autonomo,
        "_seleccionar_select2",
        lambda driver, indice, texto: seleccionados.append((indice, texto)),
    )
    monkeypatch.setattr(autonomo, "WebDriverWait", WaitFalso)

    ok = autonomo.ejecutar_busqueda_completa(
        DriverFalso(),
        "JUZGADO 001 CIVIL MUNICIPAL",
        "DEPARTAMENTO PRUEBA",
        "MUNICIPIO D'PRUEBA",
    )

    assert ok is True
    assert len(scripts) == 1
    assert seleccionados == [
        (1, "DEPARTAMENTO PRUEBA"),
        (2, "MUNICIPIO D'PRUEBA"),
        (5, "JUZGADO 001 CIVIL MUNICIPAL"),
    ]
    assert clics_buscar == ["buscar"]
