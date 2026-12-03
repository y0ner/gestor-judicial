<div align="center">
  <img src="icono.png" alt="Gestor Judicial" width="96" />
  <h2>Gestor Judicial</h2>
  <h4>Aplicación de escritorio para gestionar procesos judiciales, llamadas y tareas, que cruza los radicados de los PDF de estados con tus procesos activos.</h4>

  <p>
    <a href="https://github.com/y0ner/gestor-judicial/releases"><img src="https://img.shields.io/github/v/release/y0ner/gestor-judicial?label=Release" alt="Release" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/y0ner/gestor-judicial" alt="Licencia" /></a>
    <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12" /></a>
  </p>

  <p><a href="README.md">English</a> · Español</p>

  <p>
    <a href="#capturas">Capturas</a> &bull;
    <a href="#funciones">Funciones</a> &bull;
    <a href="#modos-de-almacenamiento">Modos de almacenamiento</a> &bull;
    <a href="#instalación-propia">Instalación propia</a> &bull;
    <a href="#privacidad">Privacidad</a> &bull;
    <a href="#contribuir">Contribuir</a> &bull;
    <a href="#licencia">Licencia</a>
  </p>

  <p>
    <a href="https://gestor-judicial.vercel.app">Sitio web</a> &bull;
    <a href="CHANGELOG.md">Registro de cambios</a> &bull;
    <a href="https://www.linkedin.com/in/yoner-isaza-3b6165400">Contacto</a>
  </p>

  <p>Versión actual: <strong>1.0.0</strong> &mdash; <a href="CHANGELOG.md">notas de la versión</a></p>
</div>

> [!NOTE]
> Este repositorio es una demostración pública con datos ficticios. No hay una versión descargable. Para una instalación oficial, contáctame ([GitHub @y0ner](https://github.com/y0ner) / [LinkedIn](https://www.linkedin.com/in/yoner-isaza-3b6165400)). O compílala tú mismo: mira [Instalación propia](#instalación-propia).

## Capturas

<p align="center">
  <img src="docs/screenshots/feature-graphic.png" alt="Vista general de Gestor Judicial" width="820" />
</p>

<p align="center">
  <img src="docs/screenshots/1.png" alt="Listado de procesos en la pestaña Institucionales" width="410" />
  <img src="docs/screenshots/2.png" alt="Comparador de estados con 3 coincidencias en un PDF de estado" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/3.png" alt="Modal de edición de un proceso" width="410" />
  <img src="docs/screenshots/4.png" alt="Registro de llamadas" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/5.png" alt="Tareas pendientes y completadas" width="410" />
  <img src="docs/screenshots/6.png" alt="Historial de coincidencias con totales" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/7.png" alt="Configuración de la aplicación con tarjeta de almacenamiento" width="410" />
</p>

<p align="center">
  <em>Capturas tomadas con Chrome headless a 1366×768 usando los datos ficticios de demostración.</em>
</p>

## Acerca del proyecto

Gestor Judicial nació como herramienta privada de uso diario en una oficina de abogados para llevar el control de procesos judiciales, llamadas de clientes, tareas pendientes y estados judiciales publicados en PDF. Esta es la versión pública del proyecto, precargada con datos completamente ficticios (los radicados de ejemplo empiezan por `99999`, un código de municipio que no existe, y los juzgados de demostración son `Juzgado 01 Civil Municipal` y `Juzgado 02 de Familia`).

Está construida en Python 3.12 con [Eel](https://github.com/python-eel/Eel), pensada para Windows 10/11 y también compatible con Linux. Eel abre la ventana en Chrome o Edge (en modo app) y, si no encuentra ninguno, usa el navegador predeterminado del sistema. En modo local funciona completamente sin internet gracias a sus fuentes incluidas y a SQLite. Sitio web del proyecto: [gestor-judicial.vercel.app](https://gestor-judicial.vercel.app).

## Funciones

| Función | Detalles |
|---|---|
| **Listado de procesos** | Cinco pestañas: `Institucionales`, `Particulares`, `Poderes`, `Archivados` y `Llamadas`. Columnas: `No.`, `CAJA`, `NOMBRE`, `TIPO DE PROCESO`, `RADICADO` (23 dígitos con botón de copiar), `ESTADO ACTUAL` (etiqueta de color), `ANOTACIONES` y `FECHA ÚLT.`. Incluye búsqueda en todos los campos y filtro por caja. |
| **Gestión de procesos** | Agregar, editar (clic en cualquier fila), archivar, restaurar y eliminar procesos. Valida que el radicado y la pareja caja + número no se repitan dentro de la misma pestaña. Los registros en `Poderes` pueden promoverse a `Institucionales` o `Particulares`. |
| **Registro de llamadas** | Registra llamadas directamente desde un proceso con fecha y detalles; permite consultarlas en la pestaña `Llamadas`, editarlas, borrarlas, filtrarlas e imprimir el listado. |
| **Tablero de tareas** | Gestiona `Tareas Pendientes` y `Tareas Completadas`: agrega nuevas tareas, marca o desmarca para moverlas entre columnas y elimínalas cuando ya no hagan falta. |
| **Comparador de estados** | En la vista `Principal`, elige un juzgado para listar sus PDF ordenados de forma descendente según la fecha del nombre del archivo (formatos `DD DE MES DE YYYY` y `D-M-YYYY`). `Comparar` extrae los radicados de 23 dígitos (incluidos los escritos en grupos con guiones, espacios o puntos como `99999-40-03-001-2025-00123-00`) y los cruza con los procesos activos (`Institucionales` y `Particulares`). Incluye `Abrir PDF` (visor del sistema) e `Ir a la Web`. |
| **Historial de coincidencias** | Guarda automáticamente cada coincidencia en `Historial` con tarjetas de resumen (`Total Coincidencias`, `Hoy`, `Últimos 7 días`, `Últimos 30 días`, `Juzgados` y `Archivos`), buscador y filtro por juzgado. |
| **Búsqueda web automática** | `Ir a la Web` (o el botón del globo) abre Chrome con Selenium en el portal público externo de publicaciones procesales y selecciona departamento, municipio y despacho oficial (`nombre_oficial_despacho`) configurados en `config.json`. Requiere Chrome; Selenium Manager obtiene el driver automáticamente. No forma parte de la demo porque requiere departamento y municipio reales. |
| **Configuración y uso sin internet** | Permite elegir la carpeta de estados, crear cajas, crear tipos de estado con color y consultar el modo activo en la tarjeta `Almacenamiento` (muestra `Cerrar sesión` en modo Supabase). Incluye localmente las fuentes `Poppins` y `Material Icons` para operar sin conexión. |

## Modos de almacenamiento

El backend implementa el mismo contrato [`Almacen`](backend/storage/base.py), de modo que la interfaz y los servicios funcionan igual sin importar dónde se guarden los datos:

- **Modo local (por defecto):** SQLite en `gestor.db`, junto a `app.py` o al `.exe`. La primera vez se crea la base y se llena con los datos ficticios de [`backend/storage/semilla_demo.json`](backend/storage/semilla_demo.json) (35 procesos, 8 llamadas, 6 tareas, 10 cajas, 6 tipos de estado y 6 coincidencias en el historial). Con `GESTOR_DEMO=0` se crea vacía. No requiere cuenta ni configuración previa.
- **Modo Supabase (opcional):** Se activa cuando el `.env` define `SUPABASE_URL` y `SUPABASE_ANON_KEY`. Al abrir la app aparece una pantalla de inicio de sesión (Supabase Auth con correo y contraseña). La base es **cerrada**: Row Level Security (RLS) activado en las 7 tablas, el rol `anon` no tiene permisos y solo los usuarios agregados por el administrador en `public.miembros` pueden leer o escribir (un usuario sin permiso ve *"Tu usuario no tiene acceso a esta base de datos"*). La app nunca utiliza la clave `service_role`. El esquema está en [`supabase/migrations/`](supabase/migrations/) y [`supabase/seed.sql`](supabase/seed.sql) incluye los mismos datos ficticios de forma opcional.

Ambas implementaciones pasan la misma batería de pruebas de contrato en [`tests/contrato_almacen.py`](tests/contrato_almacen.py).

## Instalación propia

### Requisitos

- **Python 3.12**
- **Git**
- **Google Chrome** o **Microsoft Edge** (usados por Eel para abrir la ventana; Chrome también es necesario para la búsqueda web con Selenium)
- **Sistema operativo:** Windows 10/11 (principal) o Linux

### Ejecutar desde el código fuente

```bash
git clone https://github.com/y0ner/gestor-judicial.git
cd gestor-judicial
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Sin archivo `.env`, la aplicación arranca en modo SQLite local con los datos ficticios y los PDF de demostración de `demo/estados/`.

### Variables de entorno y `config.json`

Crea un archivo `.env` junto a `app.py` (o junto a `GestorJudicial.exe`) tomando como base [`.env.example`](.env.example):

| Variable | Para qué |
|---|---|
| `SUPABASE_URL`, `SUPABASE_ANON_KEY` | Activan el modo Supabase y la pantalla de inicio de sesión (clave pública publishable/anon, nunca `service_role`). |
| `GESTOR_ESTADOS_DIR` | Carpeta raíz con los PDF de estados (una subcarpeta por juzgado). Solo se lee al crear `config.json` la primera vez; después se cambia en Configuración. Por defecto: `demo/estados/`. |
| `GESTOR_DEMO` | `0` crea la base SQLite local vacía, sin datos de demostración (solo aplica a una base nueva). |
| `GESTOR_DATA_DIR` | Variable de entorno del sistema (no del `.env`) que indica la carpeta donde viven `config.json`, `gestor.db` y `.env`. |

`config.json` se genera automáticamente en el primer arranque y guarda `estados_folder`, `juzgados` (nombre visible → `nombre_oficial_despacho`) y `busqueda_web` (`departamento` y `municipio` para el bot).

### Modo Supabase (tu propio proyecto)

1. Crea un proyecto en Supabase.
2. En **Authentication → Sign In / Providers**, desactiva **"Allow new users to sign up"**.
3. Aplica el esquema: ejecuta `supabase link --project-ref <ref>` y `supabase db push` con la CLI de Supabase, o pega [`supabase/migrations/20261203012304_esquema_inicial.sql`](supabase/migrations/20261203012304_esquema_inicial.sql) en el SQL Editor.
4. *(Opcional)* Carga los datos ficticios ejecutando [`supabase/seed.sql`](supabase/seed.sql) en el SQL Editor.
5. En **Authentication → Users → Add user**, crea un usuario (correo y contraseña) y autorízalo en el SQL Editor:
   ```sql
   insert into public.miembros (user_id)
   select id from auth.users where email = 'correo@ejemplo.com';
   ```
6. Copia [`.env.example`](.env.example) como `.env` junto a `app.py` (o al `.exe`) y completa `SUPABASE_URL` y `SUPABASE_ANON_KEY` (**Project Settings → API**, clave publishable/anon).
7. Abre la aplicación: pedirá iniciar sesión antes de mostrar los datos.

### Ejecutar las pruebas

Instala las dependencias de desarrollo y corre las pruebas:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Sin conexión pasan **112** pruebas y se saltan **18** pruebas de integración que requieren un Supabase local.

Para correr las pruebas contra un Supabase local (requiere Docker y la CLI de Supabase):

1. Inicia Supabase local y aplica la migración junto con la semilla:
   ```bash
   supabase start
   supabase db reset
   ```
2. Crea un usuario de prueba y agrega su `user_id` a `public.miembros`.
3. Ejecuta el módulo de pruebas de Supabase definiendo `SUPABASE_TEST_URL`, `SUPABASE_TEST_ANON_KEY`, `SUPABASE_TEST_EMAIL` y `SUPABASE_TEST_PASSWORD`:
   ```bash
   python -m pytest tests/test_almacen_supabase.py
   ```

### Compilar el ejecutable de Windows (`.exe`)

PyInstaller solo compila para el sistema operativo en el que se ejecuta, así que debes correrlo en Windows:

```bash
pip install -r requirements-dev.txt
pyinstaller --noconfirm GestorJudicial.spec
```

El resultado queda en `dist/GestorJudicial/GestorJudicial.exe` (carpeta de ~126 MB). Incluye la interfaz web, `semilla_demo.json` y los PDF de demostración; `config.json`, `gestor.db` y el `.env` (si decides usarlo) van junto al `.exe`.

## Privacidad

- **Modo local:** Todo permanece en tu equipo (`gestor.db` y `config.json`). No hay cuentas, analítica ni telemetría. Las fuentes van incluidas en el repositorio; la interfaz no solicita recursos a ningún CDN externo.
- **Salidas a internet solo bajo demanda:** Únicamente hay tráfico de red cuando pulsas **Ir a la Web** (abre el portal público externo con Selenium) o cuando configuras el modo Supabase hacia tu propio proyecto.
- **Datos del repositorio:** Todos los nombres, radicados (empiezan por `99999`, código de municipio inexistente), juzgados y PDF incluidos son ficticios.

## Arquitectura y tecnologías

- **Ejecución y librerías:** Python 3.12 · Eel 0.18.2 (interfaz HTML/CSS/JS en `web/`, sin frameworks) · pypdf 7.2.0 · Selenium 4.54.0 · python-dotenv 1.2.4 · supabase-py 2.34.1 (solo modo Supabase) · SQLite (`sqlite3`, biblioteca estándar).
- **Desarrollo y empaquetado:** PyInstaller 6.22.3 · pytest 9.2.0 · fpdf2 2.9.0 (solo para el script que genera los PDF de demostración).
- [`app.py`](app.py): API de Eel que expone las operaciones al frontend (`{success, data, message}`).
- [`backend/services/`](backend/services/): Traduce entre las columnas de la interfaz y la capa de almacenamiento; mantiene caché en memoria.
- [`backend/storage/`](backend/storage/): Contrato `Almacen` (`base.py`), `SqliteAlmacen` (`sqlite.py`), `SupabaseAlmacen` (`supabase.py`) y vocabulario de hojas y columnas (`hojas.py`).
- [`backend/utils/`](backend/utils/): Configuración (`config_manager.py`), rutas en desarrollo y PyInstaller (`rutas.py`), lectura de fechas y radicados en PDF (`file_handler.py`) e historial (`database.py`).
- [`autos/autonomo.py`](autos/autonomo.py): Bot de búsqueda web con Selenium en el portal público de publicaciones procesales.
- [`tools/`](tools/): [`generar_estados_demo.py`](tools/generar_estados_demo.py) (genera los PDF ficticios) y [`semilla_a_sql.py`](tools/semilla_a_sql.py) (genera `supabase/seed.sql`).
- `demo/estados/`: 8 PDF de estados ficticios (4 por juzgado), identificados con la franja `"DOCUMENTO FICTICIO DE DEMOSTRACIÓN - Gestor Judicial"`.

## Cómo se construyó

Un agente jefe (Claude Code) separó el almacenamiento detrás del contrato `Almacen` con pruebas compartidas, redactó los briefs en [`docs/agentes/briefs/`](docs/agentes/briefs/), revisó cada pull request, probó la aplicación real (Eel con Chrome headless y Supabase local en Docker) y tomó las capturas. Agentes de Gemini implementaron cada tarea en su propia rama y git worktree (almacenamiento SQLite, comparador de PDF y bot con Selenium, adaptador de Supabase con inicio de sesión y esta documentación), revisadas por pull request.

## Contribuir

Las contribuciones son bienvenidas. Consulta [`CONTRIBUTING.md`](CONTRIBUTING.md) antes de abrir un pull request para ver cómo ejecutar las pruebas, las reglas del repositorio (datos ficticios con radicados `99999`, sin claves ni `.env`, API de Eel estable y cumplimiento del contrato de almacenamiento) y los scripts para regenerar activos de demostración.

## Licencia

- **Código:** [Licencia MIT](LICENSE).
- **Fuentes incluidas:** Poppins bajo [SIL Open Font License 1.1](web/fonts/OFL-Poppins.txt); Material Icons bajo [Apache License 2.0](web/fonts/LICENSE-MaterialIcons.txt).
- **Dependencias:** Eel (MIT), pypdf (BSD-3-Clause), Selenium (Apache-2.0), python-dotenv (BSD-3-Clause), supabase-py (MIT).
- **Herramientas de desarrollo:** pytest (MIT), fpdf2 (LGPL-3.0, usada únicamente para generar los PDF de demostración; no va empaquetada en la app), PyInstaller (GPL-2.0 con excepción que permite distribuir el ejecutable bajo cualquier licencia).
- **Aviso:** Esta aplicación no está afiliada a la Rama Judicial; la búsqueda web automatizada abre un sitio público externo.
