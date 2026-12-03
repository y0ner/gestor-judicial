"""Pruebas del almacenamiento local en SQLite y la carga de la semilla."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3
import threading

import pytest

from backend.storage import crear_almacen
from backend.storage.hojas import (
    HOJA_INSTITUCIONALES,
    HOJAS_PROCESOS,
)
from backend.storage.sqlite import SqliteAlmacen
from tests.contrato_almacen import ContratoAlmacen

RUTA_SEMILLA = Path(__file__).resolve().parent.parent / "backend" / "storage" / "semilla_demo.json"
UTC = timezone.utc


def _cargar_semilla():
    with RUTA_SEMILLA.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


class TestAlmacenSqlite(ContratoAlmacen):
    @pytest.fixture
    def almacen(self, tmp_path):
        return SqliteAlmacen(tmp_path / "prueba.db", sembrar=False)


def test_semilla_se_carga_en_base_nueva(tmp_path):
    ruta = tmp_path / "datos" / "gestor.db"
    almacen = SqliteAlmacen(ruta)
    semilla = _cargar_semilla()

    assert almacen.modo == "local"
    assert almacen.requiere_sesion is False

    for hoja in HOJAS_PROCESOS:
        esperados = [p for p in semilla["procesos"] if p["hoja"] == hoja]
        assert len(almacen.listar_procesos(hoja)) == len(esperados)

    llamadas = almacen.listar_llamadas()
    assert len(llamadas) == 8
    assert all(l["proceso_id"] is not None for l in llamadas)
    assert all(almacen.obtener_proceso(l["proceso_id"]) is not None for l in llamadas)

    assert len(almacen.listar_tareas()) == 6
    assert len(almacen.listar_cajas()) == 10
    assert len(almacen.listar_estados()) == 6
    assert len(almacen.listar_historial()) == 6

    with sqlite3.connect(ruta) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 1


def test_reabrir_no_duplica(tmp_path):
    ruta = tmp_path / "gestor.db"
    primero = SqliteAlmacen(ruta)
    conteos_iniciales = {
        hoja: len(primero.listar_procesos(hoja)) for hoja in HOJAS_PROCESOS
    }
    conteos_llamadas = len(primero.listar_llamadas())
    conteos_tareas = len(primero.listar_tareas())
    conteos_cajas = len(primero.listar_cajas())
    conteos_estados = len(primero.listar_estados())
    conteos_historial = len(primero.listar_historial())

    segundo = SqliteAlmacen(ruta)
    for hoja in HOJAS_PROCESOS:
        assert len(segundo.listar_procesos(hoja)) == conteos_iniciales[hoja]
    assert len(segundo.listar_llamadas()) == conteos_llamadas
    assert len(segundo.listar_tareas()) == conteos_tareas
    assert len(segundo.listar_cajas()) == conteos_cajas
    assert len(segundo.listar_estados()) == conteos_estados
    assert len(segundo.listar_historial()) == conteos_historial

    # Si se creó con sembrar=False, reabrir con sembrar=True tampoco siembra.
    ruta_vacia = tmp_path / "vacia.db"
    SqliteAlmacen(ruta_vacia, sembrar=False)
    reabierta = SqliteAlmacen(ruta_vacia, sembrar=True)
    assert reabierta.listar_tareas() == []
    assert reabierta.listar_cajas() == []


def test_sembrar_false_deja_todo_vacio(tmp_path):
    almacen = SqliteAlmacen(tmp_path / "vacia.db", sembrar=False)

    for hoja in HOJAS_PROCESOS:
        assert almacen.listar_procesos(hoja) == []
    assert almacen.listar_llamadas() == []
    assert almacen.listar_tareas() == []
    assert almacen.listar_cajas() == []
    assert almacen.listar_estados() == []
    assert almacen.listar_historial() == []


def test_concurrencia_ocho_hilos(tmp_path):
    almacen = SqliteAlmacen(tmp_path / "hilos.db", sembrar=False)
    barrera = threading.Barrier(8)
    errores = []
    candado_errores = threading.Lock()

    def trabajador(indice):
        try:
            barrera.wait(timeout=5)
            for n in range(25):
                almacen.insertar_tarea(f"Hilo {indice} - Tarea {n}")
        except Exception as exc:
            with candado_errores:
                errores.append(exc)

    hilos = [threading.Thread(target=trabajador, args=(i,)) for i in range(8)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join(timeout=15)

    assert errores == []
    assert len(almacen.listar_tareas()) == 200


def test_fechas_con_zona_horaria_y_historial_sembrado(tmp_path):
    ruta = tmp_path / "fechas.db"
    almacen = SqliteAlmacen(ruta)
    semilla = _cargar_semilla()

    for hoja in HOJAS_PROCESOS:
        for proceso in almacen.listar_procesos(hoja):
            if proceso["fecha_ultima"] is not None:
                assert proceso["fecha_ultima"].tzinfo == UTC

    for llamada in almacen.listar_llamadas():
        assert llamada["fecha_llamada"].tzinfo == UTC

    historial = almacen.listar_historial()
    assert all(h["fecha"].tzinfo == UTC for h in historial)

    esperado = sorted(
        (
            {
                "radicado": e["radicado"],
                "juzgado": e["juzgado"],
                "archivo_origen": e["archivo_origen"],
                "fecha": datetime.fromisoformat(e["fecha"]).astimezone(UTC),
            }
            for e in semilla["historial"]
        ),
        key=lambda e: e["fecha"],
        reverse=True,
    )
    assert historial == esperado

    bogota = timezone(timedelta(hours=-5))
    fecha_local = datetime(2026, 11, 20, 10, 30, tzinfo=bogota)
    pid = almacen.insertar_proceso(
        HOJA_INSTITUCIONALES, {"nombre": "Prueba UTC", "fecha_ultima": fecha_local}
    )
    proceso = almacen.obtener_proceso(pid)
    assert proceso["fecha_ultima"] == datetime(2026, 11, 20, 15, 30, tzinfo=UTC)
    assert proceso["fecha_ultima"].tzinfo == UTC

    with sqlite3.connect(ruta) as conn:
        fecha_guardada = conn.execute(
            "SELECT fecha_ultima FROM procesos WHERE id = ?", (pid,)
        ).fetchone()[0]
    assert fecha_guardada.endswith("+00:00")


def test_empate_en_historial_y_validaciones_catalogo(tmp_path):
    ruta = tmp_path / "extra.db"
    almacen = SqliteAlmacen(ruta, sembrar=False)

    with pytest.raises(ValueError, match="positivo"):
        almacen.insertar_caja(0)
    with pytest.raises(ValueError, match="positivo"):
        almacen.insertar_caja(-2)
    with pytest.raises(ValueError, match="vacío"):
        almacen.insertar_estado("   ", "verde")

    misma_fecha = datetime(2026, 11, 25, 12, 0, tzinfo=UTC).isoformat()
    with sqlite3.connect(ruta) as conn:
        conn.execute(
            "INSERT INTO historial (radicado, juzgado, archivo_origen, fecha) VALUES (?, ?, ?, ?)",
            ("99999" + "1" * 18, "Juzgado A", "a.pdf", misma_fecha),
        )
        conn.execute(
            "INSERT INTO historial (radicado, juzgado, archivo_origen, fecha) VALUES (?, ?, ?, ?)",
            ("99999" + "2" * 18, "Juzgado A", "b.pdf", misma_fecha),
        )
        conn.commit()

    historial = almacen.listar_historial()
    assert [h["archivo_origen"] for h in historial] == ["b.pdf", "a.pdf"]


def test_crear_almacen_sin_env_devuelve_sqlite(tmp_path, monkeypatch):
    ruta_db = tmp_path / "gestor.db"
    monkeypatch.setenv("GESTOR_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("GESTOR_DB_PATH", str(ruta_db))
    monkeypatch.delenv("SUPABASE_URL", raising=False)

    almacen = crear_almacen()
    assert isinstance(almacen, SqliteAlmacen)
    assert almacen.modo == "local"
    assert ruta_db.exists()
    assert len(almacen.listar_cajas()) == 10
