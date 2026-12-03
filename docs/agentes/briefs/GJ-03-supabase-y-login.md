# Brief GJ-03 · Adaptador de Supabase, migraciones e inicio de sesión

- **Rama:** `feat/supabase` · **Worktree:** `../worktrees/gestor-judicial-feat-supabase`
- **Lee primero:** `AGENTS.md`, `backend/storage/base.py` (contrato), `backend/storage/hojas.py`,
  `backend/storage/__init__.py`, `backend/services/sesion.py`, `tests/contrato_almacen.py`,
  `tests/almacen_memoria.py` (implementación de referencia), `web/script.js` (`iniciarApp`,
  `manejarRespuesta`) y `web/index.html`.
- **Objetivo:** que una instalación oficial pueda usar Supabase en vez de SQLite: código del
  adaptador, esquema versionado con RLS cerrado (solo miembros autorizados) y una pantalla de
  inicio de sesión que aparece **solo** en modo Supabase.

## Contexto (por qué)

- `crear_almacen()` usa `from .supabase import SupabaseAlmacen` y lo crea con
  `SupabaseAlmacen(url, clave_anon)` si el `.env` trae `SUPABASE_URL`. El módulo no existe.
- La base es **cerrada**: el registro público está apagado en Supabase, el rol `anon` no ve
  nada y solo los usuarios que el administrador agrega a la tabla `miembros` pueden leer y
  escribir. La app nunca usa la clave `service_role`.
- Ya existen los servicios de sesión (`estado_sesion_impl`, `iniciar_sesion_impl`,
  `cerrar_sesion_impl`) y su API de Eel en `app.py`: `estado_sesion()`,
  `iniciar_sesion(email, password)`, `cerrar_sesion()`. Cualquier servicio responde
  `{success: false, error: "sesion"}` si se lanza `SesionRequerida`.
- Librería: `supabase==2.34.1` (lee su API en `.venv/lib/python3.12/site-packages/supabase`,
  `postgrest`, `supabase_auth`; no inventes métodos). PostgREST devuelve como máximo 1000
  filas por consulta: pagina con `.range()`.
- La migración vacía ya existe con su nombre correcto: `supabase/migrations/20261203012304_esquema_inicial.sql`.

## Archivos permitidos

- `backend/storage/supabase.py` (**nuevo**)
- `supabase/migrations/20261203012304_esquema_inicial.sql` (está vacío)
- `supabase/seed.sql` (**nuevo**, lo genera tu script)
- `tools/semilla_a_sql.py` (**nuevo**)
- `tests/test_almacen_supabase.py` (**nuevo**)
- `tests/test_semilla_sql.py` (**nuevo**)
- `web/index.html` (solo: el bloque de inicio de sesión, la tarjeta de "Almacenamiento" en
  Configuración y el `<script>` de `view-login.js`)
- `web/scripts/view-login.js` (**nuevo**)
- `web/styles/_login.css` (**nuevo**) y `web/style.css` (solo la línea `@import`)
- `web/script.js` (solo `iniciarApp` y el `manejarRespuesta` de la línea ~236)

## Qué hacer

1. **Migración** (`esquema_inicial.sql`), en minúsculas y `snake_case`:
   - Tablas en `public` con los mismos campos y significados que el contrato:
     `procesos` (`id bigint generated always as identity primary key`, `categoria text not
     null check (categoria in ('institucional','particular','poder'))`, `archivado boolean not
     null default false`, `numero integer`, `caja integer`, `nombre`, `tipo_proceso`,
     `radicado`, `estado_actual`, `anotaciones`, `id_poder` como `text not null default ''`,
     `fecha_ultima timestamptz`, `creado_en timestamptz not null default now()`),
     `llamadas` (`proceso_id bigint references procesos(id) on delete set null`,
     `fecha_llamada timestamptz not null`, ...), `tareas` (`estado` con `check`), `cajas`
     (`numero integer primary key check (numero > 0)`), `tipos_estado` (índice único sobre
     `lower(estado)`), `historial` (`fecha timestamptz not null default now()`,
     `unique (radicado, archivo_origen)`).
   - Índices: `procesos (categoria, archivado)`, `procesos (radicado)`, `llamadas (proceso_id)`,
     `historial (fecha desc, id desc)`.
   - `miembros (user_id uuid primary key references auth.users(id) on delete cascade,
     creado_en timestamptz not null default now())`.
   - Esquema `private` (no expuesto por la API) con
     `private.es_miembro() returns boolean language sql stable security definer
     set search_path = ''` que devuelve `exists (select 1 from public.miembros where user_id =
     (select auth.uid()))`. `revoke execute ... from public, anon`; `grant usage on schema
     private to authenticated`; `grant execute ... to authenticated`.
   - RLS **activado** en todas las tablas de `public` (incluida `miembros`).
     Políticas separadas por operación (`for select`, `for insert`, `for update`,
     `for delete`) `to authenticated` con `using ((select private.es_miembro()))` y, en
     insert/update, `with check ((select private.es_miembro()))`. En `miembros`, solo
     `for select to authenticated using (user_id = (select auth.uid()))` (los miembros los
     agrega el administrador desde el SQL Editor).
   - Privilegios: `revoke all on <cada tabla> from anon;` y
     `grant select, insert, update, delete on <tablas de datos> to authenticated;`
     (en `miembros`, solo `select`). Nada para `anon`. Sin funciones en `public`.
   - Comentario al inicio con cómo agregar un miembro:
     `insert into public.miembros (user_id) select id from auth.users where email = '...';`
2. **`tools/semilla_a_sql.py`** genera `supabase/seed.sql` desde
   `backend/storage/semilla_demo.json` (misma correspondencia que el contrato: hoja →
   categoría/archivado; llamadas enlazadas por `proceso_radicado` con un subselect; fechas tal
   cual con su offset). Textos escapados como literales SQL (comillas simples dobladas).
   Determinista. Ejecútalo y haz commit del resultado.
3. **`backend/storage/supabase.py`** → `class SupabaseAlmacen(Almacen)`, `modo = "supabase"`,
   `requiere_sesion = True`:
   - `__init__(url, clave, cliente=None)`: crea el cliente con `create_client` salvo que se
     pase uno (las pruebas inyectan un doble). Sin red en el constructor.
   - `iniciar_sesion`: `auth.sign_in_with_password`; credenciales malas →
     `CredencialesInvalidas`; error de red → `ErrorDeConexion`. `cerrar_sesion`:
     `auth.sign_out()` y olvida la sesión. `sesion_activa`/`usuario_actual` según la sesión.
   - Todo método de datos sin sesión → `SesionRequerida`. Si PostgREST responde JWT expirado
     (401 / `PGRST301` / `PGRST303`), intenta **una vez** `auth.refresh_session()` y repite; si
     falla, `SesionRequerida`.
   - Errores `httpx` de conexión o tiempo → `ErrorDeConexion`. Código Postgres `23505` en
     cajas/estados → `ValueError` con los mismos mensajes que `tests/almacen_memoria.py`.
   - Fechas: envía `isoformat()` y convierte lo que llega con `datetime.fromisoformat`
     (con zona horaria). `listar_*` paginan de 1000 en 1000.
   - `actualizar_estado_tarea`/`eliminar_tarea`: busca el id de la primera tarea con ese texto
     (`order("id").limit(1)`) y opera por id. `guardar_coincidencia`: `upsert(...,
     on_conflict="radicado,archivo_origen", ignore_duplicates=True)`.
4. **Pruebas**:
   - `tests/test_almacen_supabase.py`:
     a) Unitarias con un **doble** del cliente (clase propia que registra llamadas y devuelve
        respuestas preparadas; sin red): sin sesión → `SesionRequerida`; credenciales malas →
        `CredencialesInvalidas`; `httpx.ConnectError` → `ErrorDeConexion`; JWT expirado →
        refresca una vez y repite; `23505` → `ValueError`; paginación de 2500 filas en 3
        páginas; conversión de fechas.
     b) `class TestAlmacenSupabaseLocal(ContratoAlmacen)` que solo corre si existen
        `SUPABASE_TEST_URL`, `SUPABASE_TEST_ANON_KEY`, `SUPABASE_TEST_EMAIL` y
        `SUPABASE_TEST_PASSWORD` (si no, `pytest.skip` a nivel de módulo para esa clase). El
        fixture inicia sesión y **vacía** las seis tablas de datos antes de cada prueba
        (como miembro, con `delete().neq("id", 0)` o equivalente). El jefe la correrá contra
        un Supabase local.
     c) Que un cliente `anon` sin sesión no lee filas de `procesos`: recibe error de permiso
        (`42501`) o una lista vacía (también solo con las variables de entorno).
   - `tests/test_semilla_sql.py`: el script es determinista y su salida es igual a
     `supabase/seed.sql`; el SQL tiene tantos `insert` de procesos como la semilla; no contiene
     `service_role`, tokens JWT (busca el prefijo armado como `"ey" + "J"`, para no escribirlo
     literal en el repo) ni URLs `supabase.co`.
5. **Interfaz de inicio de sesión** (solo modo Supabase):
   - `web/index.html`: un `<section id="vista-login" class="hidden">` a pantalla completa
     (encima de todo) con el ícono de la app, título "Gestor Judicial", campos correo y
     contraseña, botón "Iniciar sesión" y un párrafo para errores. En Configuración, una
     tarjeta "Almacenamiento" que muestra "Local (SQLite, datos de demostración)" o
     "Supabase · <correo>" y, solo en Supabase, un botón "Cerrar sesión".
   - `web/scripts/view-login.js`: `verificarSesion()` (llama a `eel.estado_sesion()` y
     devuelve true si no se requiere sesión o ya está activa), `mostrarLogin()`,
     `ocultarLogin()`, el envío con Enter y botón (deshabilitado mientras espera),
     `renderizarAlmacenamiento(estado)` y `cerrarSesionUI()` (cierra, limpia el
     `localStorage` de la app con `clearCache()` y muestra el login).
   - `web/script.js`: en `iniciarApp`, antes de cargar datos, `if (!(await verificarSesion()))
     { mostrarLogin(); return; }`; al iniciar sesión con éxito se llama a `iniciarApp()` de
     nuevo. En `manejarRespuesta` (la de la línea ~236), si `respuesta.error === 'sesion'`,
     `mostrarLogin()` y `return false` sin alerta.
   - Estilos en `_login.css` con las variables de `styles/_variables.css` (nada de colores
     sueltos).
   - En modo local (sin `.env`) la app debe verse y comportarse **exactamente igual** que hoy.

## Criterios de aceptación

- [ ] `.venv/bin/python -m pytest tests/test_almacen_supabase.py tests/test_semilla_sql.py` en
      verde (la parte local se salta sin variables de entorno).
- [ ] `.venv/bin/python -m pytest` completo en verde.
- [ ] `grep -rn "service_role" backend web tools` no devuelve nada.
- [ ] `grep -n "enable row level security" supabase/migrations/*.sql | wc -l` es 7.
- [ ] `grep -niE "to anon|grant .* anon" supabase/migrations/*.sql` no devuelve nada.
- [ ] No tocaste archivos ni partes fuera de la lista.

## Qué se probará en el entorno real (lo hace el humano / el jefe)

El jefe levanta Supabase local (`supabase start`), aplica la migración y la semilla, crea un
usuario y lo agrega a `miembros`, corre la parte (b) y (c) de las pruebas, y abre la app con
un `.env` local: aparece el login, entra, ve los datos, cierra sesión. Con `anon` sin sesión,
`/rest/v1/procesos` responde error de permiso y no devuelve filas.
