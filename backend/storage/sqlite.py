"""Almacenamiento local en SQLite con esquema versionado y semilla de demostración."""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import threading

from .base import Almacen
from .hojas import (
    CATEGORIAS,
    CATEGORIA_POR_HOJA,
    HOJA_ARCHIVADOS,
    TAREA_COMPLETADA,
    TAREA_PENDIENTE,
    validar_hoja_de_procesos,
)

ESQUEMA_SQL = """
CREATE TABLE IF NOT EXISTS procesos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria TEXT NOT NULL CHECK (categoria IN ('institucional', 'particular', 'poder')),
    archivado INTEGER NOT NULL DEFAULT 0,
    numero INTEGER,
    caja INTEGER,
    nombre TEXT NOT NULL DEFAULT '',
    tipo_proceso TEXT NOT NULL DEFAULT '',
    radicado TEXT NOT NULL DEFAULT '',
    estado_actual TEXT NOT NULL DEFAULT '',
    anotaciones TEXT NOT NULL DEFAULT '',
    id_poder TEXT NOT NULL DEFAULT '',
    fecha_ultima TEXT
);

CREATE INDEX IF NOT EXISTS idx_procesos_categoria_archivado
    ON procesos (categoria, archivado);

CREATE INDEX IF NOT EXISTS idx_procesos_radicado
    ON procesos (radicado);

CREATE TABLE IF NOT EXISTS llamadas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proceso_id INTEGER REFERENCES procesos(id) ON DELETE SET NULL,
    fecha_llamada TEXT NOT NULL,
    radicado TEXT NOT NULL DEFAULT '',
    nombre TEXT NOT NULL DEFAULT '',
    tipo_proceso TEXT NOT NULL DEFAULT '',
    detalles TEXT NOT NULL DEFAULT '',
    numero INTEGER,
    caja INTEGER
);

CREATE INDEX IF NOT EXISTS idx_llamadas_proceso_id
    ON llamadas (proceso_id);

CREATE TABLE IF NOT EXISTS tareas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    texto TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('Pendiente', 'Completada'))
);

CREATE TABLE IF NOT EXISTS cajas (
    numero INTEGER PRIMARY KEY CHECK (numero > 0)
);

CREATE TABLE IF NOT EXISTS tipos_estado (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    estado TEXT NOT NULL UNIQUE COLLATE NOCASE,
    color TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    radicado TEXT NOT NULL DEFAULT '',
    juzgado TEXT NOT NULL DEFAULT '',
    archivo_origen TEXT NOT NULL,
    fecha TEXT NOT NULL,
    UNIQUE (radicado, archivo_origen)
);

CREATE INDEX IF NOT EXISTS idx_historial_fecha
    ON historial (fecha DESC, id DESC);
"""

_CAMPOS_PROCESO_TEXTO = frozenset(
    ("nombre", "tipo_proceso", "radicado", "estado_actual", "anotaciones", "id_poder")
)
_CAMPOS_LLAMADA_TEXTO = frozenset(("radicado", "nombre", "tipo_proceso", "detalles"))
_ESTADOS_TAREA = frozenset((TAREA_PENDIENTE, TAREA_COMPLETADA))

_SET_PROCESO = {
    "numero": "numero = ?",
    "caja": "caja = ?",
    "nombre": "nombre = ?",
    "tipo_proceso": "tipo_proceso = ?",
    "radicado": "radicado = ?",
    "estado_actual": "estado_actual = ?",
    "anotaciones": "anotaciones = ?",
    "id_poder": "id_poder = ?",
    "fecha_ultima": "fecha_ultima = ?",
}

_SET_LLAMADA = {
    "proceso_id": "proceso_id = ?",
    "fecha_llamada": "fecha_llamada = ?",
    "radicado": "radicado = ?",
    "nombre": "nombre = ?",
    "tipo_proceso": "tipo_proceso = ?",
    "detalles": "detalles = ?",
    "numero": "numero = ?",
    "caja": "caja = ?",
}

_COLS_PROCESO = (
    "id, categoria, archivado, numero, caja, nombre, tipo_proceso, "
    "radicado, estado_actual, anotaciones, id_poder, fecha_ultima"
)
_COLS_LLAMADA = (
    "id, proceso_id, fecha_llamada, radicado, nombre, tipo_proceso, detalles, numero, caja"
)


def _texto(valor):
    return "" if valor is None else str(valor)


def _a_iso_utc(valor):
    """Convierte un datetime (o cadena ISO) a texto ISO 8601 en UTC."""
    if valor is None or valor == "":
        return None
    dt = datetime.fromisoformat(valor) if isinstance(valor, str) else valor
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.isoformat()


def _desde_iso(valor):
    """Convierte texto ISO 8601 a datetime con zona horaria."""
    if not valor:
        return None
    dt = datetime.fromisoformat(valor)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _ubicacion_para_insertar(hoja, campos):
    if hoja == HOJA_ARCHIVADOS:
        categoria = (campos or {}).get("categoria") or "institucional"
        if categoria not in CATEGORIAS:
            raise ValueError(f"Categoría desconocida: '{categoria}'.")
        return categoria, 1
    return CATEGORIA_POR_HOJA[hoja], 0


def _proceso_desde_fila(fila):
    return {
        "id": fila["id"],
        "categoria": fila["categoria"],
        "archivado": bool(fila["archivado"]),
        "numero": fila["numero"],
        "caja": fila["caja"],
        "nombre": fila["nombre"],
        "tipo_proceso": fila["tipo_proceso"],
        "radicado": fila["radicado"],
        "estado_actual": fila["estado_actual"],
        "anotaciones": fila["anotaciones"],
        "id_poder": fila["id_poder"],
        "fecha_ultima": _desde_iso(fila["fecha_ultima"]),
    }


def _llamada_desde_fila(fila):
    return {
        "id": fila["id"],
        "proceso_id": fila["proceso_id"],
        "fecha_llamada": _desde_iso(fila["fecha_llamada"]),
        "radicado": fila["radicado"],
        "nombre": fila["nombre"],
        "tipo_proceso": fila["tipo_proceso"],
        "numero": fila["numero"],
        "caja": fila["caja"],
        "detalles": fila["detalles"],
    }


class SqliteAlmacen(Almacen):
    """Implementación local de ``Almacen`` sobre un archivo SQLite."""

    modo = "local"

    def __init__(self, ruta, sembrar=True):
        self._ruta = Path(ruta)
        if str(self._ruta) != ":memory:":
            self._ruta.parent.mkdir(parents=True, exist_ok=True)
        # Eel ejecuta peticiones desde varios hilos: serializamos las escrituras.
        self._candado = threading.Lock()
        self._inicializar(sembrar)

    @contextmanager
    def _conexion(self):
        conn = sqlite3.connect(self._ruta, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            with conn:
                yield conn
        finally:
            conn.close()

    def _inicializar(self, sembrar):
        with self._candado:
            with self._conexion() as conn:
                version = conn.execute("PRAGMA user_version").fetchone()[0]
                if version != 0:
                    return
                for sentencia in ESQUEMA_SQL.split(";"):
                    limpia = sentencia.strip()
                    if limpia:
                        conn.execute(limpia)
                if sembrar:
                    self._sembrar(conn)
                conn.execute("PRAGMA user_version = 1")

    def _sembrar(self, conn):
        ruta_semilla = Path(__file__).with_name("semilla_demo.json")
        with ruta_semilla.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        for numero in datos.get("cajas", []):
            conn.execute("INSERT INTO cajas (numero) VALUES (?)", (numero,))

        for estado in datos.get("estados", []):
            conn.execute(
                "INSERT INTO tipos_estado (estado, color) VALUES (?, ?)",
                (estado["estado"], estado["color"]),
            )

        for tarea in datos.get("tareas", []):
            conn.execute(
                "INSERT INTO tareas (texto, estado) VALUES (?, ?)",
                (tarea["texto"], tarea["estado"]),
            )

        radicado_a_id = {}
        for proceso in datos.get("procesos", []):
            hoja = proceso["hoja"]
            validar_hoja_de_procesos(hoja)
            categoria, archivado = _ubicacion_para_insertar(hoja, proceso)
            radicado = _texto(proceso.get("radicado"))
            cursor = conn.execute(
                """
                INSERT INTO procesos (
                    categoria, archivado, numero, caja, nombre, tipo_proceso,
                    radicado, estado_actual, anotaciones, id_poder, fecha_ultima
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    categoria,
                    archivado,
                    proceso.get("numero"),
                    proceso.get("caja"),
                    _texto(proceso.get("nombre")),
                    _texto(proceso.get("tipo_proceso")),
                    radicado,
                    _texto(proceso.get("estado_actual")),
                    _texto(proceso.get("anotaciones")),
                    _texto(proceso.get("id_poder")),
                    _a_iso_utc(proceso.get("fecha_ultima")),
                ),
            )
            if radicado:
                radicado_a_id[radicado] = cursor.lastrowid

        for llamada in datos.get("llamadas", []):
            proceso_radicado = _texto(llamada.get("proceso_radicado"))
            proceso_id = radicado_a_id.get(proceso_radicado) if proceso_radicado else None
            conn.execute(
                """
                INSERT INTO llamadas (
                    proceso_id, fecha_llamada, radicado, nombre, tipo_proceso,
                    detalles, numero, caja
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    proceso_id,
                    _a_iso_utc(llamada.get("fecha_llamada")),
                    _texto(llamada.get("radicado")),
                    _texto(llamada.get("nombre")),
                    _texto(llamada.get("tipo_proceso")),
                    _texto(llamada.get("detalles")),
                    llamada.get("numero"),
                    llamada.get("caja"),
                ),
            )

        for entrada in datos.get("historial", []):
            conn.execute(
                """
                INSERT INTO historial (radicado, juzgado, archivo_origen, fecha)
                VALUES (?, ?, ?, ?)
                """,
                (
                    _texto(entrada.get("radicado")),
                    _texto(entrada.get("juzgado")),
                    entrada["archivo_origen"],
                    _a_iso_utc(entrada.get("fecha")),
                ),
            )

    # --- Procesos -----------------------------------------------------------------------

    def listar_procesos(self, hoja):
        validar_hoja_de_procesos(hoja)
        with self._conexion() as conn:
            if hoja == HOJA_ARCHIVADOS:
                filas = conn.execute(
                    "SELECT " + _COLS_PROCESO + " FROM procesos WHERE archivado = 1 ORDER BY id ASC"
                ).fetchall()
            else:
                filas = conn.execute(
                    "SELECT "
                    + _COLS_PROCESO
                    + " FROM procesos WHERE archivado = 0 AND categoria = ? ORDER BY id ASC",
                    (CATEGORIA_POR_HOJA[hoja],),
                ).fetchall()
        return [_proceso_desde_fila(f) for f in filas]

    def obtener_proceso(self, proceso_id):
        with self._conexion() as conn:
            fila = conn.execute(
                "SELECT " + _COLS_PROCESO + " FROM procesos WHERE id = ?",
                (proceso_id,),
            ).fetchone()
        return _proceso_desde_fila(fila) if fila else None

    def insertar_proceso(self, hoja, campos):
        validar_hoja_de_procesos(hoja)
        campos = campos or {}
        categoria, archivado = _ubicacion_para_insertar(hoja, campos)
        valores = (
            categoria,
            archivado,
            campos.get("numero"),
            campos.get("caja"),
            _texto(campos.get("nombre")),
            _texto(campos.get("tipo_proceso")),
            _texto(campos.get("radicado")),
            _texto(campos.get("estado_actual")),
            _texto(campos.get("anotaciones")),
            _texto(campos.get("id_poder")),
            _a_iso_utc(campos.get("fecha_ultima")),
        )
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO procesos (
                        categoria, archivado, numero, caja, nombre, tipo_proceso,
                        radicado, estado_actual, anotaciones, id_poder, fecha_ultima
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    valores,
                )
                return cursor.lastrowid

    def actualizar_proceso(self, proceso_id, hoja, campos):
        validar_hoja_de_procesos(hoja)
        if hoja == HOJA_ARCHIVADOS:
            asignaciones = ["archivado = ?"]
            parametros = [1]
        else:
            asignaciones = ["archivado = ?", "categoria = ?"]
            parametros = [0, CATEGORIA_POR_HOJA[hoja]]

        for clave, valor in (campos or {}).items():
            sentencia = _SET_PROCESO.get(clave)
            if not sentencia:
                continue
            asignaciones.append(sentencia)
            if clave in _CAMPOS_PROCESO_TEXTO:
                parametros.append(_texto(valor))
            elif clave == "fecha_ultima":
                parametros.append(_a_iso_utc(valor))
            else:
                parametros.append(valor)

        parametros.append(proceso_id)
        sql = "UPDATE procesos SET " + ", ".join(asignaciones) + " WHERE id = ?"
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(sql, tuple(parametros))
                return cursor.rowcount > 0

    def eliminar_proceso(self, proceso_id):
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute("DELETE FROM procesos WHERE id = ?", (proceso_id,))
                return cursor.rowcount > 0

    # --- Llamadas -----------------------------------------------------------------------

    def listar_llamadas(self):
        with self._conexion() as conn:
            filas = conn.execute(
                "SELECT " + _COLS_LLAMADA + " FROM llamadas ORDER BY id ASC"
            ).fetchall()
        return [_llamada_desde_fila(f) for f in filas]

    def insertar_llamada(self, campos):
        campos = campos or {}
        fecha_llamada = campos.get("fecha_llamada")
        if fecha_llamada is None:
            fecha_llamada = datetime.now(timezone.utc)
        valores = (
            campos.get("proceso_id"),
            _a_iso_utc(fecha_llamada),
            _texto(campos.get("radicado")),
            _texto(campos.get("nombre")),
            _texto(campos.get("tipo_proceso")),
            _texto(campos.get("detalles")),
            campos.get("numero"),
            campos.get("caja"),
        )
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO llamadas (
                        proceso_id, fecha_llamada, radicado, nombre, tipo_proceso,
                        detalles, numero, caja
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    valores,
                )
                return cursor.lastrowid

    def actualizar_llamada(self, llamada_id, campos):
        asignaciones = []
        parametros = []
        for clave, valor in (campos or {}).items():
            sentencia = _SET_LLAMADA.get(clave)
            if not sentencia:
                continue
            asignaciones.append(sentencia)
            if clave in _CAMPOS_LLAMADA_TEXTO:
                parametros.append(_texto(valor))
            elif clave == "fecha_llamada":
                if valor is None:
                    raise ValueError("La fecha de la llamada no puede estar vacía.")
                parametros.append(_a_iso_utc(valor))
            else:
                parametros.append(valor)

        if not asignaciones:
            with self._conexion() as conn:
                fila = conn.execute(
                    "SELECT 1 FROM llamadas WHERE id = ?", (llamada_id,)
                ).fetchone()
                return fila is not None

        parametros.append(llamada_id)
        sql = "UPDATE llamadas SET " + ", ".join(asignaciones) + " WHERE id = ?"
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(sql, tuple(parametros))
                return cursor.rowcount > 0

    def eliminar_llamada(self, llamada_id):
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute("DELETE FROM llamadas WHERE id = ?", (llamada_id,))
                return cursor.rowcount > 0

    # --- Tareas -------------------------------------------------------------------------

    def listar_tareas(self):
        with self._conexion() as conn:
            filas = conn.execute(
                "SELECT id, texto, estado FROM tareas ORDER BY id ASC"
            ).fetchall()
        return [{"id": f["id"], "texto": f["texto"], "estado": f["estado"]} for f in filas]

    def insertar_tarea(self, texto, estado=TAREA_PENDIENTE):
        if estado not in _ESTADOS_TAREA:
            raise ValueError(f"Estado de tarea no válido: '{estado}'.")
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(
                    "INSERT INTO tareas (texto, estado) VALUES (?, ?)",
                    (texto, estado),
                )
                return cursor.lastrowid

    def actualizar_estado_tarea(self, texto, estado):
        if estado not in _ESTADOS_TAREA:
            raise ValueError(f"Estado de tarea no válido: '{estado}'.")
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(
                    """
                    UPDATE tareas
                    SET estado = ?
                    WHERE id = (
                        SELECT id FROM tareas WHERE texto = ? ORDER BY id ASC LIMIT 1
                    )
                    """,
                    (estado, texto),
                )
                return cursor.rowcount > 0

    def eliminar_tarea(self, texto):
        with self._candado:
            with self._conexion() as conn:
                cursor = conn.execute(
                    """
                    DELETE FROM tareas
                    WHERE id = (
                        SELECT id FROM tareas WHERE texto = ? ORDER BY id ASC LIMIT 1
                    )
                    """,
                    (texto,),
                )
                return cursor.rowcount > 0

    # --- Catálogos: cajas y tipos de estado ---------------------------------------------

    def listar_cajas(self):
        with self._conexion() as conn:
            filas = conn.execute("SELECT numero FROM cajas ORDER BY numero ASC").fetchall()
        return [f["numero"] for f in filas]

    def insertar_caja(self, numero):
        if isinstance(numero, bool) or not isinstance(numero, int) or numero <= 0:
            raise ValueError("El número de caja debe ser un entero positivo.")
        with self._candado:
            try:
                with self._conexion() as conn:
                    conn.execute("INSERT INTO cajas (numero) VALUES (?)", (numero,))
            except sqlite3.IntegrityError as exc:
                raise ValueError(f"La caja '{numero}' ya existe.") from exc

    def listar_estados(self):
        with self._conexion() as conn:
            filas = conn.execute(
                "SELECT estado, color FROM tipos_estado ORDER BY id ASC"
            ).fetchall()
        return [{"estado": f["estado"], "color": f["color"]} for f in filas]

    def insertar_estado(self, estado, color):
        estado_limpio = (estado or "").strip()
        if not estado_limpio:
            raise ValueError("El nombre del estado no puede estar vacío.")
        color_final = color if color else "default"
        with self._candado:
            try:
                with self._conexion() as conn:
                    conn.execute(
                        "INSERT INTO tipos_estado (estado, color) VALUES (?, ?)",
                        (estado_limpio, color_final),
                    )
            except sqlite3.IntegrityError as exc:
                raise ValueError(f"El estado '{estado}' ya existe.") from exc

    # --- Historial de coincidencias -----------------------------------------------------

    def guardar_coincidencia(self, radicado, juzgado, archivo_origen):
        fecha_actual = datetime.now(timezone.utc).isoformat()
        with self._candado:
            with self._conexion() as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO historial (radicado, juzgado, archivo_origen, fecha)
                    VALUES (?, ?, ?, ?)
                    """,
                    (_texto(radicado), _texto(juzgado), archivo_origen, fecha_actual),
                )

    def listar_historial(self, limite=50):
        limite_sql = -1 if limite is None else max(0, int(limite))
        with self._conexion() as conn:
            filas = conn.execute(
                """
                SELECT radicado, juzgado, archivo_origen, fecha
                FROM historial
                ORDER BY fecha DESC, id DESC
                LIMIT ?
                """,
                (limite_sql,),
            ).fetchall()
        return [
            {
                "radicado": f["radicado"],
                "juzgado": f["juzgado"],
                "archivo_origen": f["archivo_origen"],
                "fecha": _desde_iso(f["fecha"]),
            }
            for f in filas
        ]
