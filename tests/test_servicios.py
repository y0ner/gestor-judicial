"""Servicios que usa app.py: misma forma de respuesta que la versión con hojas de cálculo."""

from datetime import datetime, timezone

import pytest

from backend import services
from backend.services.comun import clear_cache
from backend.storage import ErrorDeConexion, SesionRequerida, set_almacen
from backend.storage.hojas import (
    COLUMNAS_LLAMADA,
    COLUMNAS_PODER,
    COLUMNAS_PROCESO,
    HOJA_ARCHIVADOS,
    HOJA_INSTITUCIONALES,
    HOJA_LLAMADAS,
    HOJA_PARTICULARES,
    HOJA_PODERES,
    HOJAS,
    LLAVE_ID,
)
from backend.utils import database
from tests.almacen_memoria import AlmacenMemoria


@pytest.fixture
def almacen():
    a = AlmacenMemoria()
    set_almacen(a)
    clear_cache()
    yield a
    set_almacen(None)
    clear_cache()


def fila(**extra):
    datos = {
        "No.": "1",
        "CAJA": "3",
        "NOMBRE": "Ana Prueba",
        "TIPO DE PROCESO": "Alimentos",
        "RADICADO": "99999311000220250001200",
        "ESTADO ACTUAL": "Demanda admitida",
        "ANOTACIONES": "",
    }
    datos.update(extra)
    return datos


def procesos(hoja):
    r = services.obtener_procesos(hoja, force_refresh=True)
    assert r["success"], r
    return r["data"]


def test_registro_con_columnas_en_orden_e_id(almacen):
    assert services.agregar_proceso(HOJA_INSTITUCIONALES, fila())["success"]
    (registro,) = procesos(HOJA_INSTITUCIONALES)
    assert list(registro.keys()) == COLUMNAS_PROCESO + [LLAVE_ID]
    assert registro["No."] == "1" and registro["CAJA"] == "3"
    assert isinstance(registro[LLAVE_ID], int)
    datetime.strptime(registro["FECHA ÚLT."], "%d/%m/%Y %H:%M:%S")


def test_orden_por_caja_y_numero(almacen):
    for numero, caja, rad in [("2", "5", "1" * 23), ("1", "5", "2" * 23), ("9", "1", "3" * 23)]:
        services.agregar_proceso(HOJA_PARTICULARES, fila(**{"No.": numero, "CAJA": caja, "RADICADO": rad}))
    orden = [(r["CAJA"], r["No."]) for r in procesos(HOJA_PARTICULARES)]
    assert orden == [("1", "9"), ("5", "1"), ("5", "2")]


def test_radicado_y_ubicacion_unicos_en_la_hoja(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    r = services.agregar_proceso(HOJA_INSTITUCIONALES, fila(**{"No.": "2"}))
    assert r == {"success": False, "error": "general",
                 "message": "Ya existe un proceso con el radicado '99999311000220250001200'."}
    r = services.agregar_proceso(HOJA_INSTITUCIONALES, fila(RADICADO="1" * 23))
    assert not r["success"] and "ya está ocupada" in r["message"]
    # En otra hoja sí se permite (como en las hojas originales).
    assert services.agregar_proceso(HOJA_PARTICULARES, fila())["success"]


def test_numero_no_numerico(almacen):
    r = services.agregar_proceso(HOJA_INSTITUCIONALES, fila(**{"No.": "uno"}))
    assert not r["success"] and "No." in r["message"]


def test_actualizar_no_choca_consigo_mismo(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    pid = procesos(HOJA_INSTITUCIONALES)[0][LLAVE_ID]
    r = services.actualizar_proceso(HOJA_INSTITUCIONALES, str(pid), fila(NOMBRE="Ana Editada"))
    assert r == {"success": True, "message": "Proceso actualizado con éxito."}
    assert procesos(HOJA_INSTITUCIONALES)[0]["NOMBRE"] == "Ana Editada"


def test_actualizar_id_inexistente(almacen):
    r = services.actualizar_proceso(HOJA_INSTITUCIONALES, 404, fila())
    assert not r["success"]


def test_poder_recibe_id_y_se_promueve(almacen):
    services.agregar_proceso(HOJA_PODERES, {"NOMBRE": "Luis Poder", "TIPO DE PROCESO": "Divorcio"})
    (poder,) = procesos(HOJA_PODERES)
    assert list(poder.keys()) == COLUMNAS_PODER + [LLAVE_ID]
    assert poder["ID PODER"].startswith("P-")
    # Promover: la interfaz llama a actualizar con la hoja destino y el id del poder.
    r = services.actualizar_proceso(HOJA_PARTICULARES, poder[LLAVE_ID], fila(NOMBRE="Luis Poder"))
    assert r["success"]
    assert procesos(HOJA_PODERES) == []
    assert [p["NOMBRE"] for p in procesos(HOJA_PARTICULARES)] == ["Luis Poder"]


def test_archivar_y_restaurar(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    pid = procesos(HOJA_INSTITUCIONALES)[0][LLAVE_ID]
    assert services.mover_proceso(HOJA_INSTITUCIONALES, HOJA_ARCHIVADOS, pid)["success"]
    assert procesos(HOJA_INSTITUCIONALES) == []
    assert [p[LLAVE_ID] for p in procesos(HOJA_ARCHIVADOS)] == [pid]
    assert services.mover_proceso(HOJA_ARCHIVADOS, HOJA_PARTICULARES, pid)["success"]
    assert [p[LLAVE_ID] for p in procesos(HOJA_PARTICULARES)] == [pid]


def test_eliminar_proceso(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    pid = procesos(HOJA_INSTITUCIONALES)[0][LLAVE_ID]
    assert services.eliminar_proceso(HOJA_INSTITUCIONALES, pid)["success"]
    assert procesos(HOJA_INSTITUCIONALES) == []


def test_cache_se_invalida_al_escribir(almacen):
    assert procesos(HOJA_INSTITUCIONALES) == []
    services.obtener_procesos(HOJA_INSTITUCIONALES)  # queda en caché
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    assert len(services.obtener_procesos(HOJA_INSTITUCIONALES)["data"]) == 1


def test_llamadas(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    proceso = procesos(HOJA_INSTITUCIONALES)[0]
    assert services.registrar_llamada_impl(proceso, "Pregunta por la audiencia")["success"]
    (llamada,) = procesos(HOJA_LLAMADAS)
    assert list(llamada.keys()) == COLUMNAS_LLAMADA + [LLAVE_ID]
    assert llamada["RADICADO"] == proceso["RADICADO"] and llamada["CAJA"] == "3"
    assert almacen.listar_llamadas()[0]["proceso_id"] == proceso[LLAVE_ID]
    r = services.actualizar_registro_llamada_impl(llamada[LLAVE_ID], {"DETALLES DE LA LLAMADA": "Editada"})
    assert r["success"]
    assert procesos(HOJA_LLAMADAS)[0]["DETALLES DE LA LLAMADA"] == "Editada"
    assert services.eliminar_registro_llamada_impl(llamada[LLAVE_ID])["success"]
    assert procesos(HOJA_LLAMADAS) == []


def test_llamadas_mas_recientes_primero(almacen):
    for dia in (3, 20, 11):
        almacen.insertar_llamada({"fecha_llamada": datetime(2026, 11, dia, tzinfo=timezone.utc), "detalles": str(dia)})
    assert [l["DETALLES DE LA LLAMADA"] for l in procesos(HOJA_LLAMADAS)] == ["20", "11", "3"]


def test_llamada_sin_detalles(almacen):
    r = services.registrar_llamada_impl({"RADICADO": "1"}, "   ")
    assert not r["success"]


def test_tareas(almacen):
    assert services.agregar_tarea_impl("Revisar estados")["success"]
    assert services.obtener_tareas_impl(True)["data"] == [{"Tarea": "Revisar estados", "Estado": "Pendiente"}]
    assert services.actualizar_estado_tarea_impl("Revisar estados", "Completada")["success"]
    assert services.obtener_tareas_impl(True)["data"][0]["Estado"] == "Completada"
    assert services.actualizar_estado_tarea_impl("No existe", "Completada") == {
        "success": False, "message": "Tarea no encontrada."}
    assert not services.actualizar_estado_tarea_impl("Revisar estados", "Otro")["success"]
    assert services.eliminar_tarea_impl("Revisar estados")["success"]
    assert services.obtener_tareas_impl(True)["data"] == []


def test_cajas(almacen):
    assert services.crear_caja_impl("12")["success"]
    assert services.crear_caja_impl("3")["success"]
    assert services.obtener_cajas_impl(True)["data"] == ["3", "12"]
    assert not services.crear_caja_impl("3")["success"]
    assert not services.crear_caja_impl("abc")["success"]


def test_estados(almacen):
    assert services.crear_estado_impl("Demanda admitida", "VERDE")["success"]
    assert services.crear_estado_impl("Otro", "fucsia")["success"]
    assert services.obtener_estados_impl()["data"] == [
        {"estado": "Demanda admitida", "color": "verde"},
        {"estado": "Otro", "color": "default"},
    ]
    assert not services.crear_estado_impl("demanda admitida", "rojo")["success"]


def test_carga_inicial(almacen):
    services.agregar_proceso(HOJA_INSTITUCIONALES, fila())
    services.agregar_tarea_impl("Una tarea")
    services.crear_caja_impl("3")
    services.crear_estado_impl("Demanda admitida", "verde")
    r = services.obtener_datos_iniciales_batch_impl()
    assert r["success"]
    datos = r["data"]
    assert set(datos) == set(HOJAS) | {"Tareas", "cajas", "estados"}
    assert len(datos[HOJA_INSTITUCIONALES]) == 1
    assert datos["Tareas"] == [{"Tarea": "Una tarea", "Estado": "Pendiente"}]
    assert datos["cajas"] == ["3"]
    assert datos["estados"] == [{"estado": "Demanda admitida", "color": "verde"}]


def test_errores_de_red_y_de_sesion(almacen, monkeypatch):
    def sin_red(*a, **k):
        raise ErrorDeConexion("timeout")

    monkeypatch.setattr(almacen, "listar_procesos", sin_red)
    r = services.obtener_procesos(HOJA_INSTITUCIONALES, True)
    assert r["success"] is False and r["error"] == "no_internet"

    def sin_sesion(*a, **k):
        raise SesionRequerida()

    monkeypatch.setattr(almacen, "listar_tareas", sin_sesion)
    r = services.obtener_tareas_impl(True)
    assert r["success"] is False and r["error"] == "sesion"


def test_sesion_en_modo_sin_login(almacen):
    r = services.estado_sesion_impl()
    assert r["data"]["requiere_sesion"] is False and r["data"]["sesion_activa"] is True


def test_historial(almacen):
    database.guardar_coincidencia_db("1" * 23, "Juzgado 01 Civil Municipal", "ESTADO.pdf")
    database.guardar_coincidencia_db("1" * 23, "Juzgado 01 Civil Municipal", "ESTADO.pdf")
    (h,) = database.obtener_historial_db()
    assert h["radicado"] == "1" * 23 and h["archivo_origen"] == "ESTADO.pdf"
    # La interfaz hace new Date(item.fecha): ISO 8601 con zona horaria.
    assert datetime.fromisoformat(h["fecha"]).tzinfo is not None
