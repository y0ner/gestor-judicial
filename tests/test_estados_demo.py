"""Pruebas para los PDF ficticios de estados de demostración."""

import json
from pathlib import Path

from backend.utils import file_handler
from tools import generar_estados_demo as generador

RAIZ_REPO = Path(__file__).resolve().parent.parent
RUTA_SEMILLA = RAIZ_REPO / "backend" / "storage" / "semilla_demo.json"


def _cargar_estados_demo():
    with open(RUTA_SEMILLA, "r", encoding="utf-8") as f:
        return json.load(f)["estados_demo"]


def test_generar_estados_demo_en_tmp_y_extraer_radicados(tmp_path):
    estados = _cargar_estados_demo()
    generados = generador.generar_todos(salida=tmp_path)

    assert len(generados) == len(estados) == 8

    for estado in estados:
        ruta_pdf = tmp_path / estado["juzgado"] / estado["archivo"]
        assert ruta_pdf.is_file()
        esperados = {fila["radicado"] for fila in estado["filas"]}
        extraidos = file_handler.extraer_radicados_de_pdf(str(ruta_pdf))
        assert extraidos == esperados


def test_generacion_determinista_y_respaldo_sin_ttf(tmp_path, monkeypatch):
    salida_a = tmp_path / "run_a"
    salida_b = tmp_path / "run_b"

    rutas_a = generador.generar_todos(salida=salida_a)
    rutas_b = generador.generar_todos(salida=salida_b)

    for a, b in zip(rutas_a, rutas_b):
        assert a.read_bytes() == b.read_bytes()

    # Verifica el respaldo con fuentes base + transliteración ASCII.
    monkeypatch.setattr(generador, "RUTA_DEJAVU_SANS", Path("/no/existe/DejaVuSans.ttf"))
    monkeypatch.setattr(generador, "RUTA_DEJAVU_MONO", Path("/no/existe/DejaVuSansMono.ttf"))
    salida_fallback = tmp_path / "fallback"
    generador.generar_todos(salida=salida_fallback)

    primer_estado = _cargar_estados_demo()[0]
    pdf_fallback = salida_fallback / primer_estado["juzgado"] / primer_estado["archivo"]
    esperados = {fila["radicado"] for fila in primer_estado["filas"]}
    assert file_handler.extraer_radicados_de_pdf(str(pdf_fallback)) == esperados


def test_pdfs_demo_del_repo_existen_y_coinciden_con_semilla():
    estados = _cargar_estados_demo()
    carpeta_demo = RAIZ_REPO / "demo" / "estados"

    for estado in estados:
        ruta_pdf = carpeta_demo / estado["juzgado"] / estado["archivo"]
        assert ruta_pdf.is_file(), f"Falta el PDF de demo: {ruta_pdf}"
        esperados = {fila["radicado"] for fila in estado["filas"]}
        assert file_handler.extraer_radicados_de_pdf(str(ruta_pdf)) == esperados


def test_listar_archivos_pdf_en_demo_devuelve_orden_descendente():
    carpeta_demo = RAIZ_REPO / "demo" / "estados"
    config = {"estados_folder": str(carpeta_demo)}

    civil = file_handler.listar_archivos_pdf_logic(config, "Juzgado 01 Civil Municipal")
    familia = file_handler.listar_archivos_pdf_logic(config, "Juzgado 02 de Familia")

    assert civil == [
        "ESTADO No. 215 DEL 1-12-2026.pdf",
        "ESTADO No. 212 DEL 25 DE NOVIEMBRE DE 2026.pdf",
        "ESTADO No. 210 DEL 21-11-2026.pdf",
        "ESTADO No. 208 DEL 18-11-2026.pdf",
    ]
    assert familia == [
        "ESTADO No. 101 DEL 1-12-2026.pdf",
        "ESTADO No. 100 DEL 27 DE NOVIEMBRE DE 2026.pdf",
        "ESTADO No. 098 DEL 24-11-2026.pdf",
        "ESTADO No. 096 DEL 19-11-2026.pdf",
    ]
