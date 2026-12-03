"""Contrato de la capa de almacenamiento.

La app tiene dos implementaciones:

* ``SqliteAlmacen`` (``backend/storage/sqlite.py``): por defecto. Un archivo SQLite local que
  se crea y se llena con la semilla de demostración la primera vez. Funciona sin internet.
* ``SupabaseAlmacen`` (``backend/storage/supabase.py``): se activa solo si existe un ``.env``
  con ``SUPABASE_URL``. Exige iniciar sesión con Supabase Auth.

Reglas del contrato (las dos implementaciones las cumplen y ``tests/`` las verifica):

* Los registros se devuelven como ``dict`` con los nombres de campo de la base de datos
  (``numero``, ``caja``, ``radicado``...), nunca con los nombres de columna de la interfaz.
  La conversión a columnas ("No.", "CAJA"...) la hacen los servicios (``backend/services``).
* Los ids son enteros (``bigint`` en Postgres, ``INTEGER PRIMARY KEY`` en SQLite).
* Las fechas con hora se reciben y se devuelven como ``datetime`` con zona horaria (UTC).
* Un campo de texto vacío se guarda como ``""``; ``numero`` y ``caja`` vacíos, como ``None``.
* Los errores de validación de datos se lanzan como ``ValueError`` con un mensaje en español
  para el usuario. Los de red, como ``ErrorDeConexion``. Si hace falta iniciar sesión,
  ``SesionRequerida``.
"""

from abc import ABC, abstractmethod


class ErrorDeConexion(Exception):
    """No se pudo contactar la base de datos remota (sin internet, servidor caído...)."""


class SesionRequerida(Exception):
    """La operación necesita una sesión iniciada y no la hay (o expiró)."""


class CredencialesInvalidas(Exception):
    """El correo o la contraseña no son válidos."""


class Almacen(ABC):
    """Interfaz común de las implementaciones de almacenamiento."""

    # --- Sesión -------------------------------------------------------------------------

    #: Nombre corto del modo, para mostrarlo en Configuración ("local" o "supabase").
    modo = "base"

    @property
    def requiere_sesion(self):
        """True si hay que iniciar sesión antes de leer o escribir datos."""
        return False

    def sesion_activa(self):
        """True si hay una sesión válida (o si el modo no usa sesión)."""
        return True

    def usuario_actual(self):
        """Correo del usuario con sesión, o None."""
        return None

    def iniciar_sesion(self, email, password):
        """Inicia sesión. Lanza CredencialesInvalidas o ErrorDeConexion."""
        raise NotImplementedError("Este modo de almacenamiento no usa inicio de sesión.")

    def cerrar_sesion(self):
        """Cierra la sesión (no falla si no había)."""

    # --- Procesos (hojas Institucionales, Particulares, Poderes y Archivados) ------------

    @abstractmethod
    def listar_procesos(self, hoja):
        """Procesos de una hoja de ``hojas.HOJAS_PROCESOS``, en cualquier orden.

        Cada dict tiene: id, categoria, archivado (bool), numero (int|None), caja (int|None),
        nombre, tipo_proceso, radicado, estado_actual, anotaciones, id_poder (str),
        fecha_ultima (datetime|None).
        Hoja Archivados = archivado verdadero (de cualquier categoría); las demás = su
        categoría con archivado falso.
        """

    @abstractmethod
    def obtener_proceso(self, proceso_id):
        """El proceso con ese id (mismo formato que listar_procesos) o None."""

    @abstractmethod
    def insertar_proceso(self, hoja, campos):
        """Crea un proceso en la hoja indicada y devuelve su id.

        ``campos`` usa los nombres de la base de datos (numero, caja, nombre, tipo_proceso,
        radicado, estado_actual, anotaciones, id_poder, fecha_ultima); los que falten quedan
        vacíos. La hoja define categoria y archivado; en Archivados, ``campos`` puede traer
        ``categoria`` (por defecto 'institucional').
        """

    @abstractmethod
    def actualizar_proceso(self, proceso_id, hoja, campos):
        """Actualiza los campos dados y deja el proceso en la hoja indicada.

        Si la hoja es Archivados, archivado pasa a verdadero y la categoría no cambia; si es
        otra, categoria pasa a la de esa hoja y archivado a falso (así funcionan archivar,
        restaurar y promover un poder). Devuelve False si el id no existe.
        """

    @abstractmethod
    def eliminar_proceso(self, proceso_id):
        """Borra el proceso. Devuelve False si el id no existe."""

    # --- Llamadas -----------------------------------------------------------------------

    @abstractmethod
    def listar_llamadas(self):
        """Llamadas en cualquier orden.

        Cada dict tiene: id, proceso_id (int|None), fecha_llamada (datetime), radicado,
        nombre, tipo_proceso, numero (int|None), caja (int|None), detalles.
        """

    @abstractmethod
    def insertar_llamada(self, campos):
        """Registra una llamada (campos de listar_llamadas sin id) y devuelve su id."""

    @abstractmethod
    def actualizar_llamada(self, llamada_id, campos):
        """Actualiza los campos dados. Devuelve False si el id no existe."""

    @abstractmethod
    def eliminar_llamada(self, llamada_id):
        """Borra la llamada. Devuelve False si el id no existe."""

    # --- Tareas -------------------------------------------------------------------------

    @abstractmethod
    def listar_tareas(self):
        """Tareas en orden de creación. Cada dict: id, texto, estado ('Pendiente'|'Completada')."""

    @abstractmethod
    def insertar_tarea(self, texto, estado="Pendiente"):
        """Crea una tarea y devuelve su id."""

    @abstractmethod
    def actualizar_estado_tarea(self, texto, estado):
        """Cambia el estado de la primera tarea con ese texto exacto. False si no existe."""

    @abstractmethod
    def eliminar_tarea(self, texto):
        """Borra la primera tarea con ese texto exacto. False si no existe."""

    # --- Catálogos: cajas y tipos de estado ----------------------------------------------

    @abstractmethod
    def listar_cajas(self):
        """Números de caja (int) en orden ascendente."""

    @abstractmethod
    def insertar_caja(self, numero):
        """Crea la caja. ValueError("La caja 'N' ya existe.") si ya estaba."""

    @abstractmethod
    def listar_estados(self):
        """Tipos de estado en orden de creación. Cada dict: estado, color."""

    @abstractmethod
    def insertar_estado(self, estado, color):
        """Crea el tipo de estado. ValueError si ya existe (sin distinguir mayúsculas)."""

    # --- Historial de coincidencias ------------------------------------------------------

    @abstractmethod
    def guardar_coincidencia(self, radicado, juzgado, archivo_origen):
        """Guarda una coincidencia; si ya existía (radicado + archivo) no hace nada."""

    @abstractmethod
    def listar_historial(self, limite=50):
        """Últimas coincidencias, de la más reciente a la más antigua.

        Cada dict: radicado, juzgado, archivo_origen, fecha (datetime con zona horaria).
        Empates de fecha: primero el registrado después (id mayor).
        """
