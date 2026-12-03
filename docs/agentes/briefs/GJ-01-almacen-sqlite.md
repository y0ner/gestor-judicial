# Brief GJ-01 · Almacenamiento SQLite local con semilla de demostración

- **Rama:** `feat/almacen-sqlite` · **Worktree:** `../worktrees/gestor-judicial-feat-almacen-sqlite`
- **Lee primero:** `AGENTS.md` (reglas obligatorias), `backend/storage/base.py` (el contrato),
  `backend/storage/hojas.py` y `tests/contrato_almacen.py`.
- **Objetivo:** que la app funcione completa sin internet ni configuración: un archivo SQLite
  local que se crea la primera vez y se llena con `backend/storage/semilla_demo.json`.

## Contexto (por qué)

La app antes guardaba todo en una hoja de cálculo en la nube. El jefe ya separó una capa de
almacenamiento: `backend/storage/__init__.py::crear_almacen()` importa
`from .sqlite import SqliteAlmacen` y la crea con `SqliteAlmacen(ruta)` cuando no hay `.env`.
Ese módulo **no existe todavía**: lo escribes tú.

`tests/almacen_memoria.py` es una implementación de referencia en memoria que ya pasa las
pruebas de contrato. Úsala para entender el comportamiento esperado (por ejemplo: archivar
conserva la categoría, borrar un proceso deja `proceso_id = None` en sus llamadas, el
historial se ordena por fecha y luego por id, de mayor a menor).

## Archivos permitidos

- `backend/storage/sqlite.py` (**nuevo**)
- `tests/test_almacen_sqlite.py` (**nuevo**)
- `tests/test_semilla.py` (**nuevo**)

## Qué hacer

1. `class SqliteAlmacen(Almacen)` en `backend/storage/sqlite.py`, con `modo = "local"`.
   - `__init__(self, ruta, sembrar=True)`: crea la carpeta si falta, el esquema si la base es
     nueva y, solo si es nueva y `sembrar` es verdadero, carga la semilla. Reabrir una base
     existente **no** vuelve a sembrar. Versiona el esquema con `PRAGMA user_version = 1`.
   - Una conexión por operación (`sqlite3.connect(ruta, timeout=10)`) con
     `PRAGMA foreign_keys = ON`, dentro de `with` para que haga commit o rollback. Eel llama
     desde varios hilos: protege las escrituras con un `threading.Lock`.
   - Implementa **todos** los métodos abstractos de `base.py` con su semántica exacta.
2. Esquema (SQL en una constante del módulo, `CREATE TABLE IF NOT EXISTS`):
   - `procesos`: `id INTEGER PRIMARY KEY AUTOINCREMENT`, `categoria TEXT NOT NULL CHECK
     (categoria IN ('institucional','particular','poder'))`, `archivado INTEGER NOT NULL DEFAULT 0`,
     `numero INTEGER`, `caja INTEGER`, y `nombre`, `tipo_proceso`, `radicado`, `estado_actual`,
     `anotaciones`, `id_poder` como `TEXT NOT NULL DEFAULT ''`, `fecha_ultima TEXT`.
     Índice en `(categoria, archivado)` y en `radicado`.
   - `llamadas`: `id`, `proceso_id INTEGER REFERENCES procesos(id) ON DELETE SET NULL`,
     `fecha_llamada TEXT NOT NULL`, `radicado`, `nombre`, `tipo_proceso`, `detalles`
     (`TEXT NOT NULL DEFAULT ''`), `numero INTEGER`, `caja INTEGER`. Índice en `proceso_id`.
   - `tareas`: `id`, `texto TEXT NOT NULL`, `estado TEXT NOT NULL CHECK (estado IN
     ('Pendiente','Completada'))`.
   - `cajas`: `numero INTEGER PRIMARY KEY CHECK (numero > 0)`.
   - `tipos_estado`: `id`, `estado TEXT NOT NULL UNIQUE COLLATE NOCASE`, `color TEXT NOT NULL`.
   - `historial`: `id`, `radicado`, `juzgado`, `archivo_origen` (`TEXT NOT NULL`),
     `fecha TEXT NOT NULL`, `UNIQUE (radicado, archivo_origen)`. Índice en `fecha`.
3. Fechas: guárdalas como texto ISO 8601 **en UTC con offset** (`datetime.isoformat()` de un
   datetime con `tzinfo=timezone.utc`). Al leer, `datetime.fromisoformat`. Si te llega un
   datetime con otra zona, conviértelo a UTC antes de guardar. `archivado` se devuelve como
   `bool`.
4. Duplicados: `insertar_caja` e `insertar_estado` lanzan
   `ValueError("La caja 'N' ya existe.")` / `ValueError("El estado 'X' ya existe.")`
   (captura `sqlite3.IntegrityError`, no consultes antes). `guardar_coincidencia` usa
   `INSERT OR IGNORE`.
5. Semilla (`_sembrar`), en **una sola transacción**, leyendo
   `Path(__file__).with_name("semilla_demo.json")`:
   - `cajas`, `estados` (en orden), `tareas` (en orden).
   - `procesos`: la llave `hoja` define categoría y archivado como en el contrato; los de
     "Archivados" traen `categoria`. Convierte `fecha_ultima` a UTC.
   - `llamadas`: `proceso_id` es el id del proceso cuyo `radicado` es `proceso_radicado`.
   - `historial`: con la `fecha` de la semilla (no la hora actual).
   - Ignora `_nota` y `estados_demo` (son para los PDF de demostración).
6. `tests/test_almacen_sqlite.py`: `class TestAlmacenSqlite(ContratoAlmacen)` con el fixture
   `almacen` → `SqliteAlmacen(tmp_path / "prueba.db", sembrar=False)`. Además:
   - la semilla se carga en una base nueva: conteos por hoja iguales a los del JSON, 8 llamadas
     todas con `proceso_id` no nulo, 6 tareas, 10 cajas, 6 estados y 6 entradas de historial;
   - reabrir la misma ruta no duplica nada;
   - `sembrar=False` deja todo vacío;
   - 8 hilos insertando 25 tareas cada uno terminan con 200 tareas y sin excepciones;
   - las fechas devueltas tienen zona horaria y el historial sembrado conserva su fecha.
7. `tests/test_semilla.py` (valida el JSON, sin base de datos):
   - todos los radicados no vacíos (procesos, llamadas, historial y filas de `estados_demo`)
     tienen 23 dígitos y empiezan por `99999`;
   - dentro de cada hoja no se repiten el radicado ni la pareja (caja, número);
   - todo `estado_actual` no vacío existe en `estados`; toda caja usada existe en `cajas`;
   - cada `proceso_radicado` de llamadas existe en un proceso;
   - cada radicado del historial está en un proceso activo (Institucionales o Particulares) y
     en las filas del PDF (`estados_demo`) de ese `archivo_origen`;
   - los juzgados de `estados_demo` son exactamente las llaves de
     `backend.utils.config_manager.JUZGADOS_DEMO`.

## Criterios de aceptación

- [ ] `.venv/bin/python -m pytest tests/test_almacen_sqlite.py tests/test_semilla.py` en verde.
- [ ] `.venv/bin/python -m pytest` completo en verde (no rompes las 37 pruebas existentes).
- [ ] `grep -n "except.*:\s*pass" backend/storage/sqlite.py` no devuelve nada.
- [ ] Ninguna consulta arma SQL con f-strings o `%` sobre valores (solo parámetros `?`).
- [ ] No tocaste ningún archivo fuera de la lista.

## Qué se probará en el entorno real (lo hace el humano)

Abrir la app sin `.env`: la pestaña de procesos muestra los datos de demostración; agregar,
editar, archivar, restaurar y borrar un proceso; registrar una llamada; cerrar y volver a
abrir la app y ver que los cambios siguen ahí.
