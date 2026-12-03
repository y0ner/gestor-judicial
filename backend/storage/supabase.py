"""Implementación de ``Almacen`` respaldada por Supabase (Auth + PostgREST)."""

from datetime import datetime, timezone
import threading

import httpx
from postgrest.exceptions import APIError as PostgrestAPIError
from supabase import create_client
from supabase_auth.errors import (
    AuthError,
    AuthInvalidCredentialsError,
    AuthRetryableError,
)

from .base import (
    Almacen,
    CredencialesInvalidas,
    ErrorDeConexion,
    SesionRequerida,
)
from .hojas import (
    CATEGORIA_POR_HOJA,
    HOJA_ARCHIVADOS,
    validar_hoja_de_procesos,
)

TAMANO_PAGINA = 1000
CODIGOS_JWT_EXPIRADO = {"401", "PGRST301", "PGRST303"}
CODIGO_DUPLICADO = "23505"

CAMPOS_PROCESO_TEXTO = (
    "nombre",
    "tipo_proceso",
    "radicado",
    "estado_actual",
    "anotaciones",
    "id_poder",
)
CAMPOS_LLAMADA_TEXTO = ("radicado", "nombre", "tipo_proceso", "detalles")
COLUMNAS_PROCESO = (
    "id,categoria,archivado,numero,caja,nombre,tipo_proceso,"
    "radicado,estado_actual,anotaciones,id_poder,fecha_ultima"
)
COLUMNAS_LLAMADA = (
    "id,proceso_id,fecha_llamada,radicado,nombre,tipo_proceso,numero,caja,detalles"
)


def _a_iso(valor):
    """Convierte un datetime (o ISO string) a ISO 8601 en UTC, o None."""
    if valor is None or valor == "":
        return None
    if isinstance(valor, str):
        valor = datetime.fromisoformat(valor)
    if valor.tzinfo is None:
        valor = valor.replace(tzinfo=timezone.utc)
    else:
        valor = valor.astimezone(timezone.utc)
    return valor.isoformat()


def _a_datetime(valor):
    """Convierte una fecha ISO 8601 (o datetime) a datetime con zona horaria UTC."""
    if valor is None or valor == "":
        return None
    dt = valor if isinstance(valor, datetime) else datetime.fromisoformat(valor)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _es_error_jwt_expirado(err):
    codigo = str(getattr(err, "code", "") or "").upper()
    if codigo in CODIGOS_JWT_EXPIRADO:
        return True
    mensaje = str(getattr(err, "message", "") or "").lower()
    return "jwt expired" in mensaje


def _normalizar_proceso(fila):
    return {
        "id": fila["id"],
        "categoria": fila["categoria"],
        "archivado": bool(fila["archivado"]),
        "numero": fila.get("numero"),
        "caja": fila.get("caja"),
        "nombre": fila.get("nombre") or "",
        "tipo_proceso": fila.get("tipo_proceso") or "",
        "radicado": fila.get("radicado") or "",
        "estado_actual": fila.get("estado_actual") or "",
        "anotaciones": fila.get("anotaciones") or "",
        "id_poder": fila.get("id_poder") or "",
        "fecha_ultima": _a_datetime(fila.get("fecha_ultima")),
    }


def _normalizar_llamada(fila):
    return {
        "id": fila["id"],
        "proceso_id": fila.get("proceso_id"),
        "fecha_llamada": _a_datetime(fila.get("fecha_llamada")),
        "radicado": fila.get("radicado") or "",
        "nombre": fila.get("nombre") or "",
        "tipo_proceso": fila.get("tipo_proceso") or "",
        "numero": fila.get("numero"),
        "caja": fila.get("caja"),
        "detalles": fila.get("detalles") or "",
    }


class SupabaseAlmacen(Almacen):
    """Almacenamiento remoto en Supabase para instalaciones oficiales."""

    modo = "supabase"

    def __init__(self, url, clave, cliente=None):
        """Crea el almacén sin realizar peticiones de red en el constructor."""
        self._url = url
        self._clave = clave
        self._cliente = cliente if cliente is not None else create_client(url, clave)
        self._sesion = None
        self._usuario = None
        self._candado_sesion = threading.Lock()

    # --- Sesión -------------------------------------------------------------------------

    @property
    def requiere_sesion(self):
        return True

    def sesion_activa(self):
        return self._sesion is not None

    def usuario_actual(self):
        return self._usuario if self._sesion is not None else None

    def iniciar_sesion(self, email, password):
        """Inicia sesión con correo y contraseña en Supabase Auth."""
        try:
            respuesta = self._cliente.auth.sign_in_with_password(
                {"email": email, "password": password}
            )
        except httpx.RequestError as e:
            raise ErrorDeConexion(f"No se pudo conectar con Supabase Auth: {e}") from e
        except AuthRetryableError as e:
            raise ErrorDeConexion(f"No se pudo conectar con Supabase Auth: {e}") from e
        except AuthInvalidCredentialsError as e:
            raise CredencialesInvalidas("Correo o contraseña incorrectos.") from e
        except AuthError as e:
            estado = getattr(e, "status", None)
            if isinstance(estado, int) and estado >= 500:
                raise ErrorDeConexion(f"Error del servidor de autenticación: {e}") from e
            raise CredencialesInvalidas("Correo o contraseña incorrectos.") from e

        sesion = getattr(respuesta, "session", None)
        if sesion is None:
            raise CredencialesInvalidas("No se recibió una sesión válida.")

        usuario = getattr(respuesta, "user", None) or getattr(sesion, "user", None)
        correo = getattr(usuario, "email", None) or email
        self._verificar_membresia()
        with self._candado_sesion:
            self._sesion = sesion
            self._usuario = correo

    def _verificar_membresia(self):
        """Comprueba que el usuario recién autenticado esté en ``miembros``.

        La política de ``miembros`` solo deja ver la fila propia: si no llega ninguna, el
        usuario existe en Auth pero el administrador no le dio acceso. Sin esta comprobación
        entraría a una aplicación vacía que rechaza cada escritura.
        """
        try:
            resp = self._cliente.table("miembros").select("user_id").limit(1).execute()
        except httpx.RequestError as e:
            self._cerrar_sesion_remota()
            raise ErrorDeConexion(f"No se pudo verificar el acceso en Supabase: {e}") from e
        except PostgrestAPIError as e:
            self._cerrar_sesion_remota()
            raise ErrorDeConexion(f"No se pudo verificar el acceso en Supabase: {e}") from e
        if not resp.data:
            self._cerrar_sesion_remota()
            raise CredencialesInvalidas(
                "Tu usuario no tiene acceso a esta base de datos. "
                "Pide al administrador que te agregue."
            )

    def _cerrar_sesion_remota(self):
        try:
            self._cliente.auth.sign_out()
        except (AuthError, httpx.RequestError) as e:
            print(f"Advertencia al cerrar sesión en Supabase: {e}")

    def cerrar_sesion(self):
        """Cierra la sesión actual en Supabase Auth y limpia el estado local."""
        if not self.sesion_activa():
            with self._candado_sesion:
                self._sesion = None
                self._usuario = None
            return
        try:
            self._cliente.auth.sign_out()
        except (AuthError, httpx.RequestError) as e:
            print(f"Advertencia al cerrar sesión en Supabase: {e}")
        finally:
            self._olvidar_sesion()

    # --- Helpers internos ---------------------------------------------------------------

    def _olvidar_sesion(self):
        with self._candado_sesion:
            self._sesion = None
            self._usuario = None

    def _asegurar_sesion(self):
        if self._sesion is None:
            raise SesionRequerida("Inicia sesión para continuar.")

    def _refrescar_sesion(self, token_anterior):
        with self._candado_sesion:
            if (
                self._sesion is not None
                and getattr(self._sesion, "access_token", None) != token_anterior
            ):
                return
            try:
                respuesta = self._cliente.auth.refresh_session()
            except httpx.RequestError as e:
                raise ErrorDeConexion(f"Error de red al renovar la sesión: {e}") from e
            except AuthRetryableError as e:
                raise ErrorDeConexion(f"Error de red al renovar la sesión: {e}") from e
            except AuthError as e:
                self._sesion = None
                self._usuario = None
                raise SesionRequerida("La sesión expiró y no pudo renovarse.") from e

            sesion = getattr(respuesta, "session", None)
            if sesion is None:
                self._sesion = None
                self._usuario = None
                raise SesionRequerida("La sesión expiró y no pudo renovarse.")
            self._sesion = sesion
            usuario = getattr(respuesta, "user", None) or getattr(sesion, "user", None)
            if getattr(usuario, "email", None):
                self._usuario = usuario.email

    def _ejecutar(self, operacion):
        self._asegurar_sesion()
        token_actual = getattr(self._sesion, "access_token", None)
        try:
            return operacion()
        except httpx.RequestError as e:
            raise ErrorDeConexion(f"Error de red al consultar Supabase: {e}") from e
        except PostgrestAPIError as e:
            if not _es_error_jwt_expirado(e):
                raise
            self._refrescar_sesion(token_actual)
            try:
                return operacion()
            except httpx.RequestError as err_red:
                raise ErrorDeConexion(
                    f"Error de red al reintentar en Supabase: {err_red}"
                ) from err_red
            except PostgrestAPIError as err_reintento:
                if _es_error_jwt_expirado(err_reintento):
                    self._olvidar_sesion()
                    raise SesionRequerida(
                        "La sesión expiró y no pudo renovarse."
                    ) from err_reintento
                raise

    def _paginar(self, constructor_consulta, limite=None):
        self._asegurar_sesion()
        if limite is not None and limite <= 0:
            return []
        filas = []
        inicio = 0
        while True:
            tamano = TAMANO_PAGINA
            if limite is not None:
                restante = limite - len(filas)
                if restante <= 0:
                    break
                tamano = min(TAMANO_PAGINA, restante)
            fin = inicio + tamano - 1
            resp = self._ejecutar(
                lambda i=inicio, f=fin: constructor_consulta().range(i, f).execute()
            )
            lote = resp.data or []
            filas.extend(lote)
            if len(lote) < tamano or (limite is not None and len(filas) >= limite):
                break
            inicio += len(lote)
        return filas

    # --- Procesos -----------------------------------------------------------------------

    def listar_procesos(self, hoja):
        self._asegurar_sesion()
        validar_hoja_de_procesos(hoja)

        def construir():
            consulta = self._cliente.table("procesos").select(COLUMNAS_PROCESO)
            if hoja == HOJA_ARCHIVADOS:
                consulta = consulta.eq("archivado", True)
            else:
                consulta = consulta.eq("archivado", False).eq(
                    "categoria", CATEGORIA_POR_HOJA[hoja]
                )
            return consulta.order("id")

        return [_normalizar_proceso(f) for f in self._paginar(construir)]

    def obtener_proceso(self, proceso_id):
        resp = self._ejecutar(
            lambda: self._cliente.table("procesos")
            .select(COLUMNAS_PROCESO)
            .eq("id", proceso_id)
            .limit(1)
            .execute()
        )
        if not resp.data:
            return None
        return _normalizar_proceso(resp.data[0])

    def insertar_proceso(self, hoja, campos):
        self._asegurar_sesion()
        validar_hoja_de_procesos(hoja)
        campos = campos or {}
        if hoja == HOJA_ARCHIVADOS:
            categoria = campos.get("categoria") or "institucional"
            archivado = True
        else:
            categoria = CATEGORIA_POR_HOJA[hoja]
            archivado = False

        payload = {
            "categoria": categoria,
            "archivado": archivado,
            "numero": campos.get("numero"),
            "caja": campos.get("caja"),
            "fecha_ultima": _a_iso(campos.get("fecha_ultima")),
        }
        for campo in CAMPOS_PROCESO_TEXTO:
            payload[campo] = campos.get(campo) or ""

        resp = self._ejecutar(
            lambda: self._cliente.table("procesos").insert(payload).execute()
        )
        return int(resp.data[0]["id"])

    def actualizar_proceso(self, proceso_id, hoja, campos):
        self._asegurar_sesion()
        validar_hoja_de_procesos(hoja)
        payload = {}
        for clave, valor in (campos or {}).items():
            if clave in ("id", "categoria", "archivado"):
                continue
            if clave in CAMPOS_PROCESO_TEXTO:
                payload[clave] = "" if valor is None else valor
            elif clave == "fecha_ultima":
                payload[clave] = _a_iso(valor)
            elif clave in ("numero", "caja"):
                payload[clave] = valor

        if hoja == HOJA_ARCHIVADOS:
            payload["archivado"] = True
        else:
            payload["archivado"] = False
            payload["categoria"] = CATEGORIA_POR_HOJA[hoja]

        resp = self._ejecutar(
            lambda: self._cliente.table("procesos")
            .update(payload)
            .eq("id", proceso_id)
            .execute()
        )
        return bool(resp.data)

    def eliminar_proceso(self, proceso_id):
        resp = self._ejecutar(
            lambda: self._cliente.table("procesos")
            .delete()
            .eq("id", proceso_id)
            .execute()
        )
        return bool(resp.data)

    # --- Llamadas -----------------------------------------------------------------------

    def listar_llamadas(self):
        filas = self._paginar(
            lambda: self._cliente.table("llamadas")
            .select(COLUMNAS_LLAMADA)
            .order("id")
        )
        return [_normalizar_llamada(f) for f in filas]

    def insertar_llamada(self, campos):
        campos = campos or {}
        payload = {
            "proceso_id": campos.get("proceso_id"),
            "fecha_llamada": _a_iso(campos.get("fecha_llamada")),
            "numero": campos.get("numero"),
            "caja": campos.get("caja"),
        }
        for campo in CAMPOS_LLAMADA_TEXTO:
            payload[campo] = campos.get(campo) or ""

        resp = self._ejecutar(
            lambda: self._cliente.table("llamadas").insert(payload).execute()
        )
        return int(resp.data[0]["id"])

    def actualizar_llamada(self, llamada_id, campos):
        payload = {}
        for clave, valor in (campos or {}).items():
            if clave == "id":
                continue
            if clave in CAMPOS_LLAMADA_TEXTO:
                payload[clave] = "" if valor is None else valor
            elif clave == "fecha_llamada":
                payload[clave] = _a_iso(valor)
            elif clave in ("proceso_id", "numero", "caja"):
                payload[clave] = valor

        if not payload:
            resp = self._ejecutar(
                lambda: self._cliente.table("llamadas")
                .select("id")
                .eq("id", llamada_id)
                .limit(1)
                .execute()
            )
            return bool(resp.data)

        resp = self._ejecutar(
            lambda: self._cliente.table("llamadas")
            .update(payload)
            .eq("id", llamada_id)
            .execute()
        )
        return bool(resp.data)

    def eliminar_llamada(self, llamada_id):
        resp = self._ejecutar(
            lambda: self._cliente.table("llamadas")
            .delete()
            .eq("id", llamada_id)
            .execute()
        )
        return bool(resp.data)

    # --- Tareas -------------------------------------------------------------------------

    def listar_tareas(self):
        filas = self._paginar(
            lambda: self._cliente.table("tareas").select("id,texto,estado").order("id")
        )
        return [
            {"id": f["id"], "texto": f["texto"], "estado": f["estado"]} for f in filas
        ]

    def insertar_tarea(self, texto, estado="Pendiente"):
        resp = self._ejecutar(
            lambda: self._cliente.table("tareas")
            .insert({"texto": texto, "estado": estado})
            .execute()
        )
        return int(resp.data[0]["id"])

    def actualizar_estado_tarea(self, texto, estado):
        encontrada = self._ejecutar(
            lambda: self._cliente.table("tareas")
            .select("id")
            .eq("texto", texto)
            .order("id")
            .limit(1)
            .execute()
        )
        if not encontrada.data:
            return False
        tarea_id = encontrada.data[0]["id"]
        actualizada = self._ejecutar(
            lambda: self._cliente.table("tareas")
            .update({"estado": estado})
            .eq("id", tarea_id)
            .execute()
        )
        return bool(actualizada.data)

    def eliminar_tarea(self, texto):
        encontrada = self._ejecutar(
            lambda: self._cliente.table("tareas")
            .select("id")
            .eq("texto", texto)
            .order("id")
            .limit(1)
            .execute()
        )
        if not encontrada.data:
            return False
        tarea_id = encontrada.data[0]["id"]
        eliminada = self._ejecutar(
            lambda: self._cliente.table("tareas")
            .delete()
            .eq("id", tarea_id)
            .execute()
        )
        return bool(eliminada.data)

    # --- Catálogos: cajas y tipos de estado ---------------------------------------------

    def listar_cajas(self):
        filas = self._paginar(
            lambda: self._cliente.table("cajas").select("numero").order("numero")
        )
        return [int(f["numero"]) for f in filas]

    def insertar_caja(self, numero):
        try:
            self._ejecutar(
                lambda: self._cliente.table("cajas")
                .insert({"numero": numero})
                .execute()
            )
        except PostgrestAPIError as e:
            if str(getattr(e, "code", "") or "") == CODIGO_DUPLICADO:
                raise ValueError(f"La caja '{numero}' ya existe.") from e
            raise

    def listar_estados(self):
        filas = self._paginar(
            lambda: self._cliente.table("tipos_estado")
            .select("estado,color")
            .order("id")
        )
        return [{"estado": f["estado"], "color": f["color"]} for f in filas]

    def insertar_estado(self, estado, color):
        estado_limpio = estado.strip()
        try:
            self._ejecutar(
                lambda: self._cliente.table("tipos_estado")
                .insert({"estado": estado_limpio, "color": color})
                .execute()
            )
        except PostgrestAPIError as e:
            if str(getattr(e, "code", "") or "") == CODIGO_DUPLICADO:
                raise ValueError(f"El estado '{estado}' ya existe.") from e
            raise

    # --- Historial de coincidencias -----------------------------------------------------

    def guardar_coincidencia(self, radicado, juzgado, archivo_origen):
        self._ejecutar(
            lambda: self._cliente.table("historial")
            .upsert(
                {
                    "radicado": radicado,
                    "juzgado": juzgado,
                    "archivo_origen": archivo_origen,
                },
                on_conflict="radicado,archivo_origen",
                ignore_duplicates=True,
            )
            .execute()
        )

    def listar_historial(self, limite=50):
        filas = self._paginar(
            lambda: self._cliente.table("historial")
            .select("radicado,juzgado,archivo_origen,fecha")
            .order("fecha", desc=True)
            .order("id", desc=True),
            limite=limite,
        )
        return [
            {
                "radicado": f["radicado"],
                "juzgado": f["juzgado"],
                "archivo_origen": f["archivo_origen"],
                "fecha": _a_datetime(f["fecha"]),
            }
            for f in filas[:limite]
        ]
