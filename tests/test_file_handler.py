"""Pruebas unitarias para backend.utils.file_handler."""

import subprocess
import sys

from fpdf import FPDF

from backend.utils import file_handler


def _crear_pdf_con_lineas(ruta_pdf, lineas):
    """Genera un PDF sencillo al vuelo con fpdf2 para pruebas de extracción."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Courier", size=9)
    for linea in lineas:
        pdf.cell(0, 6, linea, new_x="LMARGIN", new_y="NEXT")
    pdf.multi_cell(35, 6, "99999-40-03-001-2025-00888-00")
    pdf.output(str(ruta_pdf))


def test_extraer_fecha_patron_1_dd_mm_aaaa():
    assert file_handler.extraer_fecha_de_nombre_archivo("ESTADO No. 208 DEL 18-11-2026.pdf") == (2026, 11, 18)
    assert file_handler.extraer_fecha_de_nombre_archivo("estado del 1-2-2025.pdf") == (2025, 2, 1)


def test_extraer_fecha_patron_2_mes_en_espanol_mayusculas_y_minusculas():
    assert file_handler.extraer_fecha_de_nombre_archivo(
        "ESTADO No. 212 DEL 25 DE NOVIEMBRE DE 2026.pdf"
    ) == (2026, 11, 25)
    assert file_handler.extraer_fecha_de_nombre_archivo(
        "estado no. 015 del 3 de marzo de 2026.pdf"
    ) == (2026, 3, 3)
    assert file_handler.extraer_fecha_de_nombre_archivo(
        "ESTADO DEL 09 De Septiembre dE 2024.pdf"
    ) == (2024, 9, 9)


def test_extraer_fecha_patron_3_fecha_simple():
    assert file_handler.extraer_fecha_de_nombre_archivo("publicacion_04-07-2026_v2.pdf") == (2026, 7, 4)


def test_extraer_fecha_invalida_o_ausente_devuelve_ceros():
    assert file_handler.extraer_fecha_de_nombre_archivo("ESTADO DEL 31-02-2026.pdf") == (0, 0, 0)
    assert file_handler.extraer_fecha_de_nombre_archivo("ESTADO DEL 30 DE FEBRERO DE 2026.pdf") == (0, 0, 0)
    assert file_handler.extraer_fecha_de_nombre_archivo("31-04-2026.pdf") == (0, 0, 0)
    assert file_handler.extraer_fecha_de_nombre_archivo("documento_sin_fecha.pdf") == (0, 0, 0)


def test_listar_archivos_pdf_ordena_mas_reciente_primero(tmp_path):
    juzgado = "Juzgado 01 Civil Municipal"
    carpeta = tmp_path / juzgado
    carpeta.mkdir()

    nombres = [
        "ESTADO No. 10 DEL 05-01-2026.pdf",
        "ESTADO No. 12 DEL 14 DE MARZO DE 2026.pdf",
        "ESTADO No. 11 DEL 20-02-2026.pdf",
        "sin_fecha.pdf",
        "notas.txt",
    ]
    for nombre in nombres:
        (carpeta / nombre).write_bytes(b"%PDF-1.4\n")

    config = {"estados_folder": str(tmp_path)}
    resultado = file_handler.listar_archivos_pdf_logic(config, juzgado)

    assert resultado == [
        "ESTADO No. 12 DEL 14 DE MARZO DE 2026.pdf",
        "ESTADO No. 11 DEL 20-02-2026.pdf",
        "ESTADO No. 10 DEL 05-01-2026.pdf",
        "sin_fecha.pdf",
    ]


def test_extraer_radicados_de_pdf_varios_formatos_y_filtros(tmp_path):
    rad_continuo = "99999400300120260021700"
    rad_guiones = "99999-40-03-001-2025-00123-00"
    rad_puntos = "99999.31.10.002.2024.00089.00"
    rad_espacios = "99999 40 03 001 2023 00401 00"

    falso_22 = "9999940030012025001234"
    falso_24 = "999994003001202500123009"
    falso_22_guiones = "99999-40-03-001-2025-00123-0"
    falso_24_guiones = "99999-40-03-001-2025-00123-000"

    ruta_pdf = tmp_path / "prueba_radicados.pdf"
    _crear_pdf_con_lineas(
        ruta_pdf,
        [
            f"1 {rad_continuo} Monitorio",
            f"2 {rad_guiones} Ejecutivo",
            f"3 {rad_puntos} Sucesion",
            f"4 {rad_espacios} Verbal",
            f"5 {falso_22} Invalido 22 digitos",
            f"6 {falso_24} Invalido 24 digitos",
            f"7 {falso_22_guiones} Invalido 22 guiones",
            f"8 {falso_24_guiones} Invalido 24 guiones",
            f"1 {falso_22} no unir fila con 22 digitos",
            "1-99999-40-03-001-2025-00999-00 no recortar prefijo",
            "123456789012   98765432109 dos columnas distintas",
            "1234567890 1234567890123 dos numeros distintos",
        ],
    )

    encontrados = file_handler.extraer_radicados_de_pdf(str(ruta_pdf))
    assert encontrados == {
        rad_continuo,
        "99999400300120250012300",
        "99999311000220240008900",
        "99999400300120230040100",
        "99999400300120250088800",
    }


def test_abrir_archivo_os_sin_shell_y_con_espacios(tmp_path, monkeypatch):
    archivo = tmp_path / "ESTADO No. 208 DEL 18-11-2026.pdf"
    archivo.write_bytes(b"%PDF-1.4\n")

    llamadas = []

    def fake_popen(cmd, *args, **kwargs):
        llamadas.append((cmd, kwargs))

    monkeypatch.setattr(subprocess, "Popen", fake_popen)
    monkeypatch.setattr(sys, "platform", "linux")

    res_linux = file_handler.abrir_archivo_os(str(archivo))
    assert res_linux["success"] is True
    assert llamadas[-1] == (["xdg-open", str(archivo)], {})

    monkeypatch.setattr(sys, "platform", "darwin")
    res_mac = file_handler.abrir_archivo_os(str(archivo))
    assert res_mac["success"] is True
    assert llamadas[-1] == (["open", str(archivo)], {})


def test_abrir_archivo_os_inexistente(tmp_path, monkeypatch):
    inexistente = tmp_path / "no existe.pdf"
    llamadas = []
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: llamadas.append(a))

    res = file_handler.abrir_archivo_os(str(inexistente))
    assert res["success"] is False
    assert llamadas == []
