"""Pruebas de contrato de la capa de almacenamiento (backend/storage/base.py).

Cada implementación hereda de ``ContratoAlmacen`` y define el fixture ``almacen`` con una
instancia VACÍA (sin semilla). Así SQLite, Supabase y el almacén en memoria de las pruebas
se comportan igual.
"""

from datetime import datetime, timedelta, timezone

import pytest

from backend.storage.hojas import (
    HOJA_ARCHIVADOS,
    HOJA_INSTITUCIONALES,
    HOJA_PARTICULARES,
    HOJA_PODERES,
)

UTC = timezone.utc


def _proceso(**extra):
    base = {
        "numero": 1,
        "caja": 2,
        "nombre": "Persona de Prueba",
        "tipo_proceso": "Alimentos",
        "radicado": "99999311000220250001200",
        "estado_actual": "Demanda admitida",
        "anotaciones": "Nota",
        "fecha_ultima": datetime(2026, 11, 20, 15, 30, tzinfo=UTC),
    }
    base.update(extra)
    return base


class ContratoAlmacen:
    # --- procesos ---------------------------------------------------------------------

    def test_insertar_y_listar_proceso(self, almacen):
        pid = almacen.insertar_proceso(HOJA_INSTITUCIONALES, _proceso())
        assert isinstance(pid, int)
        filas = almacen.listar_procesos(HOJA_INSTITUCIONALES)
        assert len(filas) == 1
        p = filas[0]
        assert p["id"] == pid
        assert p["categoria"] == "institucional"
        assert p["archivado"] is False
        assert p["numero"] == 1 and p["caja"] == 2
        assert p["nombre"] == "Persona de Prueba"
        assert p["radicado"] == "99999311000220250001200"
        assert p["id_poder"] == ""
        assert p["fecha_ultima"] == datetime(2026, 11, 20, 15, 30, tzinfo=UTC)
        assert p["fecha_ultima"].tzinfo is not None

    def test_campos_que_faltan_quedan_vacios(self, almacen):
        pid = almacen.insertar_proceso(HOJA_PODERES, {"nombre": "Solo nombre", "id_poder": "P-1"})
        p = almacen.obtener_proceso(pid)
        assert p["numero"] is None and p["caja"] is None
        assert p["radicado"] == "" and p["anotaciones"] == "" and p["estado_actual"] == ""
        assert p["categoria"] == "poder" and p["id_poder"] == "P-1"

    def test_cada_hoja_ve_solo_lo_suyo(self, almacen):
        almacen.insertar_proceso(HOJA_INSTITUCIONALES, _proceso(radicado="1" * 23))
        almacen.insertar_proceso(HOJA_PARTICULARES, _proceso(radicado="2" * 23))
        almacen.insertar_proceso(HOJA_PODERES, {"nombre": "Poder", "id_poder": "P-9"})
        almacen.insertar_proceso(HOJA_ARCHIVADOS, _proceso(radicado="3" * 23))
        assert [p["radicado"] for p in almacen.listar_procesos(HOJA_INSTITUCIONALES)] == ["1" * 23]
        assert [p["radicado"] for p in almacen.listar_procesos(HOJA_PARTICULARES)] == ["2" * 23]
        assert [p["nombre"] for p in almacen.listar_procesos(HOJA_PODERES)] == ["Poder"]
        archivados = almacen.listar_procesos(HOJA_ARCHIVADOS)
        assert [p["radicado"] for p in archivados] == ["3" * 23]
        assert archivados[0]["archivado"] is True

    def test_hoja_desconocida(self, almacen):
        with pytest.raises(ValueError):
            almacen.listar_procesos("Hoja que no existe")
        with pytest.raises(ValueError):
            almacen.insertar_proceso("Hoja que no existe", _proceso())

    def test_actualizar_campos(self, almacen):
        pid = almacen.insertar_proceso(HOJA_PARTICULARES, _proceso())
        nueva = datetime(2026, 12, 1, 8, 0, tzinfo=UTC)
        assert almacen.actualizar_proceso(
            pid, HOJA_PARTICULARES, {"nombre": "Otro", "caja": 10, "fecha_ultima": nueva}
        )
        p = almacen.obtener_proceso(pid)
        assert p["nombre"] == "Otro" and p["caja"] == 10 and p["numero"] == 1
        assert p["fecha_ultima"] == nueva

    def test_archivar_y_restaurar(self, almacen):
        pid = almacen.insertar_proceso(HOJA_PARTICULARES, _proceso())
        assert almacen.actualizar_proceso(pid, HOJA_ARCHIVADOS, {})
        p = almacen.obtener_proceso(pid)
        assert p["archivado"] is True and p["categoria"] == "particular"
        assert almacen.listar_procesos(HOJA_PARTICULARES) == []
        assert almacen.actualizar_proceso(pid, HOJA_INSTITUCIONALES, {})
        p = almacen.obtener_proceso(pid)
        assert p["archivado"] is False and p["categoria"] == "institucional"

    def test_promover_poder(self, almacen):
        pid = almacen.insertar_proceso(HOJA_PODERES, {"nombre": "Poder", "id_poder": "P-5"})
        assert almacen.actualizar_proceso(pid, HOJA_INSTITUCIONALES, _proceso(nombre="Poder"))
        assert almacen.listar_procesos(HOJA_PODERES) == []
        assert [p["id"] for p in almacen.listar_procesos(HOJA_INSTITUCIONALES)] == [pid]

    def test_id_inexistente(self, almacen):
        assert almacen.obtener_proceso(999999) is None
        assert almacen.actualizar_proceso(999999, HOJA_INSTITUCIONALES, {"nombre": "x"}) is False
        assert almacen.eliminar_proceso(999999) is False

    def test_eliminar_proceso(self, almacen):
        pid = almacen.insertar_proceso(HOJA_INSTITUCIONALES, _proceso())
        assert almacen.eliminar_proceso(pid) is True
        assert almacen.obtener_proceso(pid) is None

    # --- llamadas ---------------------------------------------------------------------

    def test_llamadas(self, almacen):
        pid = almacen.insertar_proceso(HOJA_INSTITUCIONALES, _proceso())
        fecha = datetime(2026, 11, 21, 9, 0, tzinfo=UTC)
        lid = almacen.insertar_llamada(
            {
                "proceso_id": pid,
                "fecha_llamada": fecha,
                "radicado": "99999311000220250001200",
                "nombre": "Persona de Prueba",
                "tipo_proceso": "Alimentos",
                "numero": 1,
                "caja": 2,
                "detalles": "Llamó para preguntar por la audiencia.",
            }
        )
        assert isinstance(lid, int)
        (llamada,) = almacen.listar_llamadas()
        assert llamada["id"] == lid and llamada["proceso_id"] == pid
        assert llamada["fecha_llamada"] == fecha and llamada["caja"] == 2
        assert almacen.actualizar_llamada(lid, {"detalles": "Editado"})
        assert almacen.listar_llamadas()[0]["detalles"] == "Editado"
        assert almacen.actualizar_llamada(999999, {"detalles": "x"}) is False
        assert almacen.eliminar_llamada(lid) is True
        assert almacen.listar_llamadas() == []
        assert almacen.eliminar_llamada(lid) is False

    def test_llamada_sobrevive_al_borrar_su_proceso(self, almacen):
        pid = almacen.insertar_proceso(HOJA_INSTITUCIONALES, _proceso())
        almacen.insertar_llamada(
            {"proceso_id": pid, "fecha_llamada": datetime.now(UTC), "detalles": "Hola"}
        )
        almacen.eliminar_proceso(pid)
        (llamada,) = almacen.listar_llamadas()
        assert llamada["proceso_id"] is None
        assert llamada["radicado"] == ""

    # --- tareas -----------------------------------------------------------------------

    def test_tareas(self, almacen):
        almacen.insertar_tarea("Primera")
        almacen.insertar_tarea("Segunda", "Completada")
        tareas = almacen.listar_tareas()
        assert [(t["texto"], t["estado"]) for t in tareas] == [
            ("Primera", "Pendiente"),
            ("Segunda", "Completada"),
        ]
        assert almacen.actualizar_estado_tarea("Primera", "Completada") is True
        assert almacen.listar_tareas()[0]["estado"] == "Completada"
        assert almacen.actualizar_estado_tarea("No existe", "Completada") is False
        assert almacen.eliminar_tarea("Segunda") is True
        assert [t["texto"] for t in almacen.listar_tareas()] == ["Primera"]
        assert almacen.eliminar_tarea("Segunda") is False

    def test_tarea_con_texto_repetido_afecta_solo_la_primera(self, almacen):
        almacen.insertar_tarea("Igual")
        almacen.insertar_tarea("Igual")
        almacen.eliminar_tarea("Igual")
        assert [t["texto"] for t in almacen.listar_tareas()] == ["Igual"]

    # --- catálogos --------------------------------------------------------------------

    def test_cajas_ordenadas_y_sin_repetir(self, almacen):
        for n in (10, 2, 7):
            almacen.insertar_caja(n)
        assert almacen.listar_cajas() == [2, 7, 10]
        with pytest.raises(ValueError, match="ya existe"):
            almacen.insertar_caja(7)

    def test_estados(self, almacen):
        almacen.insertar_estado("Demanda admitida", "verde")
        almacen.insertar_estado("Sentencia", "morado")
        assert almacen.listar_estados() == [
            {"estado": "Demanda admitida", "color": "verde"},
            {"estado": "Sentencia", "color": "morado"},
        ]
        with pytest.raises(ValueError, match="ya existe"):
            almacen.insertar_estado("demanda ADMITIDA", "rojo")

    # --- historial --------------------------------------------------------------------

    def test_historial_sin_duplicados_y_mas_reciente_primero(self, almacen):
        almacen.guardar_coincidencia("1" * 23, "Juzgado A", "estado1.pdf")
        almacen.guardar_coincidencia("1" * 23, "Juzgado A", "estado1.pdf")
        almacen.guardar_coincidencia("2" * 23, "Juzgado A", "estado2.pdf")
        historial = almacen.listar_historial()
        assert len(historial) == 2
        assert historial[0]["radicado"] == "2" * 23
        assert historial[0]["archivo_origen"] == "estado2.pdf"
        assert historial[0]["fecha"].tzinfo is not None
        assert abs(historial[0]["fecha"] - datetime.now(UTC)) < timedelta(minutes=5)

    def test_historial_respeta_el_limite(self, almacen):
        for i in range(5):
            almacen.guardar_coincidencia(str(i) * 23, "Juzgado A", f"e{i}.pdf")
        assert len(almacen.listar_historial(limite=3)) == 3
