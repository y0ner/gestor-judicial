"""Pruebas de SupabaseAlmacen: unitarias con doble e integración opcional contra Supabase local."""

from datetime import datetime, timedelta, timezone
import os
from types import SimpleNamespace

import httpx
import pytest
from postgrest.exceptions import APIError as PostgrestAPIError
from supabase import create_client
from supabase_auth.errors import AuthApiError, AuthInvalidCredentialsError

from backend.storage.base import CredencialesInvalidas, ErrorDeConexion, SesionRequerida
from backend.storage.hojas import (
    HOJA_ARCHIVADOS,
    HOJA_INSTITUCIONALES,
    HOJA_PARTICULARES,
)
from backend.storage.supabase import SupabaseAlmacen
from tests.contrato_almacen import ContratoAlmacen

UTC = timezone.utc

_VARS_SUPABASE_LOCAL = (
    "SUPABASE_TEST_URL",
    "SUPABASE_TEST_ANON_KEY",
    "SUPABASE_TEST_EMAIL",
    "SUPABASE_TEST_PASSWORD",
)
_TIENE_ENTORNO_LOCAL = all(os.environ.get(v, "").strip() for v in _VARS_SUPABASE_LOCAL)
_requiere_supabase_local = pytest.mark.skipif(
    not _TIENE_ENTORNO_LOCAL,
    reason="Requiere SUPABASE_TEST_URL, SUPABASE_TEST_ANON_KEY, SUPABASE_TEST_EMAIL y SUPABASE_TEST_PASSWORD.",
)


class ConsultaDoble:
    """Constructor de consultas en cadena que registra parámetros y delega ejecución."""

    def __init__(self, tabla, cliente):
        self.tabla = tabla
        self._cliente = cliente
        self.accion = None
        self.columnas = None
        self.payload = None
        self.filtros = []
        self.ordenes = []
        self.limite = None
        self.rango = None
        self.upsert_opts = None

    def select(self, *columnas):
        self.accion = "select"
        self.columnas = columnas
        return self

    def insert(self, payload):
        self.accion = "insert"
        self.payload = payload
        return self

    def upsert(self, payload, **kwargs):
        self.accion = "upsert"
        self.payload = payload
        self.upsert_opts = kwargs
        return self

    def update(self, payload):
        self.accion = "update"
        self.payload = payload
        return self

    def delete(self):
        self.accion = "delete"
        return self

    def eq(self, columna, valor):
        self.filtros.append(("eq", columna, valor))
        return self

    def neq(self, columna, valor):
        self.filtros.append(("neq", columna, valor))
        return self

    def order(self, columna, desc=False):
        self.ordenes.append((columna, desc))
        return self

    def limit(self, cantidad):
        self.limite = cantidad
        return self

    def range(self, inicio, fin):
        self.rango = (inicio, fin)
        return self

    def execute(self):
        return self._cliente._ejecutar_consulta(self)


class AuthDoble:
    """Doble de ``client.auth`` sin red."""

    def __init__(self):
        self.llamadas = []
        self.error_login = None
        self.error_logout = None
        self.error_refresh = None
        self.respuesta_login = None
        self.respuestas_refresh = []

    def sign_in_with_password(self, credenciales):
        self.llamadas.append(("sign_in_with_password", dict(credenciales)))
        if self.error_login is not None:
            raise self.error_login
        if self.respuesta_login is not None:
            return self.respuesta_login
        email = credenciales["email"]
        usuario = SimpleNamespace(email=email)
        sesion = SimpleNamespace(access_token="tok-inicial", refresh_token="ref-1", user=usuario)
        return SimpleNamespace(session=sesion, user=usuario)

    def sign_out(self):
        self.llamadas.append(("sign_out", None))
        if self.error_logout is not None:
            raise self.error_logout

    def refresh_session(self):
        self.llamadas.append(("refresh_session", None))
        if self.error_refresh is not None:
            raise self.error_refresh
        if self.respuestas_refresh:
            siguiente = self.respuestas_refresh.pop(0)
            if isinstance(siguiente, BaseException):
                raise siguiente
            return siguiente
        usuario = SimpleNamespace(email="prueba@ejemplo.invalid")
        sesion = SimpleNamespace(access_token="tok-renovado", refresh_token="ref-2", user=usuario)
        return SimpleNamespace(session=sesion, user=usuario)


class ClienteDoble:
    """Doble completo del cliente de Supabase que registra llamadas y respuestas."""

    def __init__(self):
        self.auth = AuthDoble()
        self.consultas = []
        self._respuestas = {}

    def programar(self, tabla, *respuestas):
        """Encola respuestas (``list`` de filas, ``dict``, callable o ``Exception``) para una tabla."""
        cola = self._respuestas.setdefault(tabla, [])
        cola.extend(respuestas)

    def table(self, nombre):
        return ConsultaDoble(nombre, self)

    def _ejecutar_consulta(self, consulta):
        self.consultas.append(consulta)
        cola = self._respuestas.get(consulta.tabla, [])
        if not cola:
            return SimpleNamespace(data=[])
        siguiente = cola.pop(0)
        if callable(siguiente):
            siguiente = siguiente(consulta)
        if isinstance(siguiente, BaseException):
            raise siguiente
        return SimpleNamespace(data=siguiente)


def _almacen_autenticado(doble=None):
    doble = doble or ClienteDoble()
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)
    doble.programar("miembros", [{"user_id": "00000000-0000-0000-0000-000000000001"}])
    almacen.iniciar_sesion("abogado@ejemplo.invalid", "clave-secreta-123")
    # La verificación de membresía no cuenta para las pruebas de cada operación.
    doble.consultas.clear()
    return almacen, doble


# --- (a) Pruebas unitarias con doble (sin red) ------------------------------------------


def test_constructor_sin_red_y_propiedades():
    doble = ClienteDoble()
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)
    assert almacen.modo == "supabase"
    assert almacen.requiere_sesion is True
    assert almacen.sesion_activa() is False
    assert almacen.usuario_actual() is None
    assert doble.auth.llamadas == []
    assert doble.consultas == []


def test_sin_sesion_lanza_sesion_requerida():
    doble = ClienteDoble()
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)

    operaciones = [
        lambda: almacen.listar_procesos(HOJA_INSTITUCIONALES),
        lambda: almacen.obtener_proceso(1),
        lambda: almacen.insertar_proceso(HOJA_INSTITUCIONALES, {"nombre": "X"}),
        lambda: almacen.actualizar_proceso(1, HOJA_INSTITUCIONALES, {"nombre": "Y"}),
        lambda: almacen.eliminar_proceso(1),
        lambda: almacen.listar_llamadas(),
        lambda: almacen.insertar_llamada({"detalles": "hola", "fecha_llamada": datetime.now(UTC)}),
        lambda: almacen.actualizar_llamada(1, {"detalles": "editado"}),
        lambda: almacen.eliminar_llamada(1),
        lambda: almacen.listar_tareas(),
        lambda: almacen.insertar_tarea("Una tarea"),
        lambda: almacen.actualizar_estado_tarea("Una tarea", "Completada"),
        lambda: almacen.eliminar_tarea("Una tarea"),
        lambda: almacen.listar_cajas(),
        lambda: almacen.insertar_caja(1),
        lambda: almacen.listar_estados(),
        lambda: almacen.insertar_estado("Admitida", "verde"),
        lambda: almacen.guardar_coincidencia("99999" + "0" * 18, "Juzgado", "estado.pdf"),
        lambda: almacen.listar_historial(),
    ]

    for op in operaciones:
        with pytest.raises(SesionRequerida):
            op()

    assert doble.consultas == []


def test_iniciar_y_cerrar_sesion():
    almacen, doble = _almacen_autenticado()
    assert almacen.sesion_activa() is True
    assert almacen.usuario_actual() == "abogado@ejemplo.invalid"

    almacen.cerrar_sesion()
    assert almacen.sesion_activa() is False
    assert almacen.usuario_actual() is None
    assert [c[0] for c in doble.auth.llamadas] == ["sign_in_with_password", "sign_out"]

    # Cerrar sin sesión activa no falla ni vuelve a llamar sign_out.
    almacen.cerrar_sesion()
    assert len(doble.auth.llamadas) == 2

    # Si sign_out falla por sesión expirada/red, igual olvida la sesión local.
    almacen2, doble2 = _almacen_autenticado()
    doble2.auth.error_logout = AuthApiError("Session missing", 401, "session_not_found")
    almacen2.cerrar_sesion()
    assert almacen2.sesion_activa() is False
    assert almacen2.usuario_actual() is None


@pytest.mark.parametrize(
    "error_auth",
    [
        AuthApiError("Correo o clave no validos", 400, "invalid_grant"),
        AuthInvalidCredentialsError("Faltan correo o clave"),
    ],
)
def test_credenciales_malas_lanzan_credenciales_invalidas(error_auth):
    doble = ClienteDoble()
    doble.auth.error_login = error_auth
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)

    with pytest.raises(CredencialesInvalidas):
        almacen.iniciar_sesion("abogado@ejemplo.invalid", "incorrecta")

    assert almacen.sesion_activa() is False
    assert almacen.usuario_actual() is None


def test_usuario_que_no_es_miembro_no_entra():
    doble = ClienteDoble()
    doble.programar("miembros", [])
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)

    with pytest.raises(CredencialesInvalidas, match="no tiene acceso"):
        almacen.iniciar_sesion("intruso@ejemplo.invalid", "clave-correcta")

    assert almacen.sesion_activa() is False
    assert [c[0] for c in doble.auth.llamadas] == ["sign_in_with_password", "sign_out"]
    assert doble.consultas[0].tabla == "miembros"


def test_fallo_de_red_al_verificar_membresia_lanza_error_de_conexion():
    doble = ClienteDoble()
    doble.programar("miembros", httpx.ConnectError("sin conexion"))
    almacen = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble)

    with pytest.raises(ErrorDeConexion):
        almacen.iniciar_sesion("abogado@ejemplo.invalid", "clave")

    assert almacen.sesion_activa() is False


def test_httpx_connect_error_lanza_error_de_conexion():
    doble_login = ClienteDoble()
    doble_login.auth.error_login = httpx.ConnectError("fallo de red")
    almacen_login = SupabaseAlmacen("https://ejemplo.invalid", "clave-anon-prueba", cliente=doble_login)

    with pytest.raises(ErrorDeConexion):
        almacen_login.iniciar_sesion("abogado@ejemplo.invalid", "clave")

    almacen, doble = _almacen_autenticado()
    doble.programar("procesos", httpx.ConnectError("sin conexion"))
    with pytest.raises(ErrorDeConexion):
        almacen.listar_procesos(HOJA_INSTITUCIONALES)

    doble.programar("cajas", httpx.ReadTimeout("tiempo agotado"))
    with pytest.raises(ErrorDeConexion):
        almacen.listar_cajas()


@pytest.mark.parametrize("codigo", ["PGRST301", "PGRST303", "401"])
def test_jwt_expirado_refresca_una_vez_y_repite(codigo):
    almacen, doble = _almacen_autenticado()
    doble.programar(
        "cajas",
        PostgrestAPIError({"code": codigo, "message": "JWT expired"}),
        [{"numero": 2}, {"numero": 9}],
    )

    assert almacen.listar_cajas() == [2, 9]
    assert [c[0] for c in doble.auth.llamadas] == [
        "sign_in_with_password",
        "refresh_session",
    ]
    assert len(doble.consultas) == 2


def test_jwt_expirado_si_falla_refresh_o_persiste_lanza_sesion_requerida():
    almacen, doble = _almacen_autenticado()
    doble.auth.error_refresh = AuthApiError("Refresh token expired", 400, "bad_jwt")
    doble.programar("cajas", PostgrestAPIError({"code": "PGRST301", "message": "JWT expired"}))

    with pytest.raises(SesionRequerida):
        almacen.listar_cajas()

    assert almacen.sesion_activa() is False

    # Si refresh devuelve sesión nueva pero la consulta repetida vuelve a dar 401, no reintenta otra vez.
    almacen2, doble2 = _almacen_autenticado()
    doble2.programar(
        "cajas",
        PostgrestAPIError({"code": "401", "message": "Unauthorized"}),
        PostgrestAPIError({"code": "401", "message": "Unauthorized"}),
    )

    with pytest.raises(SesionRequerida):
        almacen2.listar_cajas()

    assert [c[0] for c in doble2.auth.llamadas].count("refresh_session") == 1
    assert almacen2.sesion_activa() is False


def test_duplicados_23505_lanzan_value_error():
    almacen, doble = _almacen_autenticado()
    doble.programar("cajas", PostgrestAPIError({"code": "23505", "message": "duplicate key"}))
    with pytest.raises(ValueError, match="La caja '7' ya existe."):
        almacen.insertar_caja(7)

    doble.programar(
        "tipos_estado",
        PostgrestAPIError({"code": "23505", "message": "duplicate key"}),
    )
    with pytest.raises(ValueError, match="El estado 'Demanda admitida' ya existe."):
        almacen.insertar_estado("Demanda admitida", "verde")


def test_paginacion_2500_filas_en_3_paginas():
    almacen, doble = _almacen_autenticado()
    filas_totales = [
        {
            "id": i + 1,
            "categoria": "institucional",
            "archivado": False,
            "numero": i + 1,
            "caja": 1,
            "nombre": f"Persona {i + 1}",
            "tipo_proceso": "Alimentos",
            "radicado": f"99999{i:018d}",
            "estado_actual": "Demanda admitida",
            "anotaciones": "",
            "id_poder": "",
            "fecha_ultima": "2026-11-20T15:30:00+00:00",
        }
        for i in range(2500)
    ]

    def responder_rango(consulta):
        inicio, fin = consulta.rango
        return filas_totales[inicio : fin + 1]

    doble.programar("procesos", responder_rango, responder_rango, responder_rango)

    resultado = almacen.listar_procesos(HOJA_INSTITUCIONALES)
    assert len(resultado) == 2500
    assert resultado[0]["id"] == 1
    assert resultado[-1]["id"] == 2500
    assert [c.rango for c in doble.consultas] == [(0, 999), (1000, 1999), (2000, 2999)]


def test_conversion_fechas_entrada_y_salida():
    almacen, doble = _almacen_autenticado()
    bogota = timezone(timedelta(hours=-5))
    fecha_local = datetime(2026, 11, 20, 10, 30, tzinfo=bogota)

    doble.programar("procesos", [{"id": 15}])
    pid = almacen.insertar_proceso(
        HOJA_PARTICULARES,
        {"nombre": "Prueba", "fecha_ultima": fecha_local},
    )
    assert pid == 15
    assert doble.consultas[0].payload["fecha_ultima"] == "2026-11-20T15:30:00+00:00"

    doble.programar(
        "procesos",
        [
            {
                "id": 15,
                "categoria": "particular",
                "archivado": False,
                "numero": None,
                "caja": None,
                "nombre": "Prueba",
                "tipo_proceso": "",
                "radicado": "",
                "estado_actual": "",
                "anotaciones": "",
                "id_poder": "",
                "fecha_ultima": "2026-11-20T10:30:00-05:00",
            }
        ],
    )
    proceso = almacen.obtener_proceso(15)
    assert proceso["fecha_ultima"] == datetime(2026, 11, 20, 15, 30, tzinfo=UTC)
    assert proceso["fecha_ultima"].tzinfo == UTC

    # Fecha nula en proceso sin fecha.
    doble.programar(
        "procesos",
        [
            {
                "id": 16,
                "categoria": "poder",
                "archivado": False,
                "numero": None,
                "caja": None,
                "nombre": "Poder",
                "tipo_proceso": "Alimentos",
                "radicado": "",
                "estado_actual": "",
                "anotaciones": "",
                "id_poder": "P-1",
                "fecha_ultima": None,
            }
        ],
    )
    assert almacen.obtener_proceso(16)["fecha_ultima"] is None


def test_tareas_y_historial_operaciones_especificas():
    almacen, doble = _almacen_autenticado()

    doble.programar("tareas", [{"id": 42}], [{"id": 42, "estado": "Completada"}])
    assert almacen.actualizar_estado_tarea("Repetida", "Completada") is True
    consulta_busqueda, consulta_update = doble.consultas[0], doble.consultas[1]
    assert consulta_busqueda.ordenes == [("id", False)]
    assert consulta_busqueda.limite == 1
    assert consulta_update.accion == "update"
    assert consulta_update.filtros == [("eq", "id", 42)]

    doble.consultas.clear()
    doble.programar("tareas", [])
    assert almacen.eliminar_tarea("No existe") is False
    assert len(doble.consultas) == 1

    doble.consultas.clear()
    doble.programar("historial", [])
    almacen.guardar_coincidencia("99999" + "1" * 18, "Juzgado A", "estado1.pdf")
    c_hist = doble.consultas[0]
    assert c_hist.accion == "upsert"
    assert c_hist.upsert_opts == {
        "on_conflict": "radicado,archivo_origen",
        "ignore_duplicates": True,
    }


def test_archivar_conserva_categoria_y_restaurar_la_cambia():
    almacen, doble = _almacen_autenticado()
    doble.programar("procesos", [{"id": 9}], [{"id": 9}])

    assert almacen.actualizar_proceso(9, HOJA_ARCHIVADOS, {"nombre": "X"}) is True
    assert doble.consultas[0].payload == {"nombre": "X", "archivado": True}

    assert almacen.actualizar_proceso(9, HOJA_INSTITUCIONALES, {}) is True
    assert doble.consultas[1].payload == {
        "archivado": False,
        "categoria": "institucional",
    }


def test_llamadas_estados_historial_y_eliminaciones():
    almacen, doble = _almacen_autenticado()
    fecha = datetime(2026, 11, 21, 9, 0, tzinfo=UTC)

    doble.programar("llamadas", [{"id": 7}])
    lid = almacen.insertar_llamada(
        {
            "proceso_id": 3,
            "fecha_llamada": fecha,
            "radicado": "99999" + "1" * 18,
            "nombre": "Persona Prueba",
            "tipo_proceso": "Alimentos",
            "numero": 1,
            "caja": 2,
            "detalles": "Consulta",
        }
    )
    assert lid == 7
    assert doble.consultas[-1].payload["fecha_llamada"] == "2026-11-21T09:00:00+00:00"

    doble.programar(
        "llamadas",
        [
            {
                "id": 7,
                "proceso_id": 3,
                "fecha_llamada": "2026-11-21T09:00:00+00:00",
                "radicado": "99999" + "1" * 18,
                "nombre": "Persona Prueba",
                "tipo_proceso": "Alimentos",
                "numero": 1,
                "caja": 2,
                "detalles": "Consulta",
            }
        ],
    )
    (llamada,) = almacen.listar_llamadas()
    assert llamada["fecha_llamada"] == fecha

    doble.programar("llamadas", [{"id": 7}], [{"id": 7}])
    assert almacen.actualizar_llamada(7, {"detalles": "Actualizada"}) is True
    assert almacen.eliminar_llamada(7) is True

    doble.programar("procesos", [{"id": 3}])
    assert almacen.eliminar_proceso(3) is True

    doble.programar("tareas", [{"id": 11}], [{"id": 11, "texto": "T", "estado": "Pendiente"}])
    assert almacen.insertar_tarea("T") == 11
    assert almacen.listar_tareas() == [{"id": 11, "texto": "T", "estado": "Pendiente"}]

    doble.programar("tareas", [{"id": 11}], [{"id": 11}])
    assert almacen.eliminar_tarea("T") is True
    assert doble.consultas[-1].accion == "delete"
    assert doble.consultas[-1].filtros == [("eq", "id", 11)]

    doble.programar("tipos_estado", [{"estado": "Admitida", "color": "verde"}])
    assert almacen.listar_estados() == [{"estado": "Admitida", "color": "verde"}]

    doble.programar(
        "historial",
        [
            {
                "radicado": "99999" + "2" * 18,
                "juzgado": "Juzgado A",
                "archivo_origen": "estado.pdf",
                "fecha": "2026-11-25T10:00:00+00:00",
            }
        ],
    )
    (hist,) = almacen.listar_historial(limite=10)
    assert hist["fecha"] == datetime(2026, 11, 25, 10, 0, tzinfo=UTC)
    assert doble.consultas[-1].rango == (0, 9)
    assert doble.consultas[-1].ordenes == [("fecha", True), ("id", True)]


# --- (b) y (c) Pruebas de integración contra Supabase local (opcionales) ----------------


@_requiere_supabase_local
class TestAlmacenSupabaseLocal(ContratoAlmacen):
    @pytest.fixture
    def almacen(self):
        url = os.environ["SUPABASE_TEST_URL"]
        anon_key = os.environ["SUPABASE_TEST_ANON_KEY"]
        email = os.environ["SUPABASE_TEST_EMAIL"]
        password = os.environ["SUPABASE_TEST_PASSWORD"]

        instancia = SupabaseAlmacen(url, anon_key)
        instancia.iniciar_sesion(email, password)

        # Vaciar las 6 tablas de datos antes de cada prueba (llamadas antes que procesos por FK).
        cliente = instancia._cliente
        cliente.table("llamadas").delete().neq("id", 0).execute()
        cliente.table("procesos").delete().neq("id", 0).execute()
        cliente.table("tareas").delete().neq("id", 0).execute()
        cliente.table("cajas").delete().neq("numero", 0).execute()
        cliente.table("tipos_estado").delete().neq("id", 0).execute()
        cliente.table("historial").delete().neq("id", 0).execute()

        try:
            yield instancia
        finally:
            instancia.cerrar_sesion()


@_requiere_supabase_local
def test_anon_sin_sesion_no_lee_procesos():
    url = os.environ["SUPABASE_TEST_URL"]
    anon_key = os.environ["SUPABASE_TEST_ANON_KEY"]
    email = os.environ["SUPABASE_TEST_EMAIL"]
    password = os.environ["SUPABASE_TEST_PASSWORD"]

    miembro = SupabaseAlmacen(url, anon_key)
    miembro.iniciar_sesion(email, password)
    pid = miembro.insertar_proceso(
        HOJA_INSTITUCIONALES,
        {
            "numero": 1,
            "caja": 1,
            "nombre": "Prueba Seguridad RLS",
            "radicado": "99999000000000000000001",
        },
    )

    try:
        cliente_anon = create_client(url, anon_key)
        try:
            respuesta = cliente_anon.table("procesos").select("*").execute()
            assert respuesta.data == []
        except PostgrestAPIError as err:
            assert err.code == "42501"
    finally:
        miembro.eliminar_proceso(pid)
        miembro.cerrar_sesion()
