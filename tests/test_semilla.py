"""Validación de integridad de backend/storage/semilla_demo.json."""

from collections import defaultdict
import json
from pathlib import Path

import pytest

from backend.storage.hojas import HOJAS_ACTIVAS
from backend.utils.config_manager import JUZGADOS_DEMO

RUTA_SEMILLA = Path(__file__).resolve().parent.parent / "backend" / "storage" / "semilla_demo.json"


@pytest.fixture(scope="module")
def semilla():
    with RUTA_SEMILLA.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def _es_radicado_demo_valido(radicado):
    return len(radicado) == 23 and radicado.isdigit() and radicado.startswith("99999")


def test_radicados_tienen_23_digitos_y_prefijo_demo(semilla):
    radicados = []
    radicados.extend(p["radicado"] for p in semilla["procesos"] if p.get("radicado"))
    for llamada in semilla["llamadas"]:
        if llamada.get("radicado"):
            radicados.append(llamada["radicado"])
        if llamada.get("proceso_radicado"):
            radicados.append(llamada["proceso_radicado"])
    radicados.extend(h["radicado"] for h in semilla["historial"] if h.get("radicado"))
    for estado_pdf in semilla["estados_demo"]:
        for fila in estado_pdf["filas"]:
            if fila.get("radicado"):
                radicados.append(fila["radicado"])

    assert radicados
    for radicado in radicados:
        assert _es_radicado_demo_valido(radicado), f"Radicado inválido en semilla: {radicado!r}"


def test_sin_repetidos_dentro_de_cada_hoja(semilla):
    radicados_por_hoja = defaultdict(list)
    ubicaciones_por_hoja = defaultdict(list)

    for proceso in semilla["procesos"]:
        hoja = proceso["hoja"]
        radicado = (proceso.get("radicado") or "").strip()
        if radicado:
            radicados_por_hoja[hoja].append(radicado)
        caja = proceso.get("caja")
        numero = proceso.get("numero")
        if caja is not None and numero is not None:
            ubicaciones_por_hoja[hoja].append((caja, numero))

    for hoja, radicados in radicados_por_hoja.items():
        assert len(radicados) == len(set(radicados)), f"Radicado repetido en '{hoja}'"

    for hoja, ubicaciones in ubicaciones_por_hoja.items():
        assert len(ubicaciones) == len(set(ubicaciones)), f"Ubicación repetida en '{hoja}'"


def test_estados_y_cajas_existen_en_catalogos(semilla):
    estados_validos = {e["estado"] for e in semilla["estados"]}
    cajas_validas = set(semilla["cajas"])

    for proceso in semilla["procesos"]:
        estado = (proceso.get("estado_actual") or "").strip()
        if estado:
            assert estado in estados_validos, f"Estado desconocido: {estado!r}"
        caja = proceso.get("caja")
        if caja is not None:
            assert caja in cajas_validas, f"Caja desconocida: {caja!r}"

    for llamada in semilla["llamadas"]:
        caja = llamada.get("caja")
        if caja is not None:
            assert caja in cajas_validas, f"Caja desconocida en llamada: {caja!r}"


def test_proceso_radicado_de_llamadas_existe(semilla):
    radicados_procesos = {
        p["radicado"] for p in semilla["procesos"] if p.get("radicado")
    }
    for llamada in semilla["llamadas"]:
        rad = llamada.get("proceso_radicado")
        assert rad, "Llamada sin proceso_radicado"
        assert rad in radicados_procesos, f"proceso_radicado inexistente: {rad!r}"


def test_historial_esta_en_procesos_activos_y_estados_demo(semilla):
    radicados_activos = {
        p["radicado"]
        for p in semilla["procesos"]
        if p["hoja"] in HOJAS_ACTIVAS and p.get("radicado")
    }
    filas_por_archivo = {
        estado["archivo"]: {fila["radicado"] for fila in estado["filas"]}
        for estado in semilla["estados_demo"]
    }

    for entrada in semilla["historial"]:
        radicado = entrada["radicado"]
        archivo = entrada["archivo_origen"]
        assert radicado in radicados_activos, f"{radicado!r} no es de proceso activo"
        assert archivo in filas_por_archivo, f"Archivo no existe en estados_demo: {archivo!r}"
        assert radicado in filas_por_archivo[archivo], (
            f"{radicado!r} no aparece en filas de {archivo!r}"
        )


def test_juzgados_estados_demo_coinciden_con_config(semilla):
    juzgados_semilla = {estado["juzgado"] for estado in semilla["estados_demo"]}
    assert juzgados_semilla == set(JUZGADOS_DEMO.keys())
