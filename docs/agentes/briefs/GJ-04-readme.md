# Brief GJ-04 · README profesional (inglés + español), CONTRIBUTING y CHANGELOG

- **Rama:** `docs/readme` · **Worktree:** `../worktrees/gestor-judicial-docs-readme` · **Base:** `dev`
- **Lee primero:** `AGENTS.md`, `app.py`, `backend/storage/__init__.py`, `.env.example`,
  `supabase/migrations/20261203012304_esquema_inicial.sql`, `GestorJudicial.spec`,
  `requirements.txt`, `requirements-dev.txt`, `LICENSE`, `web/fonts/fonts.css`.
- **Objetivo:** que el GitHub del Gestor Judicial quede al nivel de
  https://github.com/y0ner/saber-pro-evaluador (imita su calidad, estructura y tono sobrio; no
  copies su contenido): README en inglés (`README.md`) y español (`README.es.md`),
  `CONTRIBUTING.md` y `CHANGELOG.md`.

## Reglas de estilo (obligatorias)

- **Sin emojis** en ningún archivo. Sin banners animados ni `capsule-render`, sin insignias de
  relleno (visitas, "made with love", redes sociales, estrellas, etc.).
- Insignias **solo** estas tres (shields.io, estilo por defecto):
  release `https://img.shields.io/github/v/release/y0ner/gestor-judicial?label=Release`,
  licencia `https://img.shields.io/github/license/y0ner/gestor-judicial`, y
  `https://img.shields.io/badge/Python-3.12-3776AB` (enlaza a `requirements.txt`).
- **No hay botón ni enlace de descarga de la app**: no existe una compilación descargable.
- Nunca nombres a clientes, abogados, despachos, ciudades ni juzgados reales. Los juzgados de la
  demo son "Juzgado 01 Civil Municipal" y "Juzgado 02 de Familia" (ficticios).
- Nada inventado: cada función, comando y número sale de este brief o del código.

## Datos del proyecto (verificados por el jefe)

- **Nombre / versión:** Gestor Judicial · **1.0.0** · fecha de la versión: **2026-12-02**.
- **Repo:** `https://github.com/y0ner/gestor-judicial` · **Licencia:** MIT (`LICENSE`).
- **Sitio web:** `https://gestor-judicial.vercel.app` (estático, sin descargas).
- **Autor y contacto:** Yoner Isaza · GitHub [@y0ner](https://github.com/y0ner) ·
  [LinkedIn](https://www.linkedin.com/in/yoner-isaza-3b6165400).
- **Qué es (frase):** desktop app for managing court cases, client calls and tasks, that
  cross-checks the case numbers (radicados) published in court status PDFs ("estados") against
  your active cases. / Aplicación de escritorio para gestionar procesos judiciales, llamadas y
  tareas, que cruza los radicados de los PDF de estados con tus procesos activos.
- **Origen (sin nombres):** nació como herramienta privada de uso diario en una oficina de
  abogados; esta es la versión pública, con datos ficticios.
- **Plataforma:** pensada para Windows 10/11; también corre en Linux. Python 3.12. La ventana la
  abre Eel en Chrome o Edge (en modo app); si no hay ninguno usa el navegador por defecto.

### Aviso obligatorio (visible, justo debajo del encabezado, en un bloque `> [!NOTE]`)

- EN: "This repository is a public demo with fictitious data. There is no downloadable build.
  For an official installation, contact me ([GitHub @y0ner](https://github.com/y0ner) /
  [LinkedIn](https://www.linkedin.com/in/yoner-isaza-3b6165400)). Or build it yourself: see
  [Self-hosting](#self-hosting)."
- ES: "Este repositorio es una demostración pública con datos ficticios. No hay una versión
  descargable. Para una instalación oficial, contáctame (...). O compílala tú mismo: mira
  [Instalación propia](#instalación-propia)." (ajusta el ancla al encabezado real).

### Funciones verificadas en la app (con los datos de demostración)

- **Listado de procesos** en pestañas: Institucionales, Particulares, Poderes, Archivados y
  Llamadas. Columnas No., Caja, Nombre, Tipo de proceso, Radicado (23 dígitos, con botón de
  copiar), Estado actual (etiqueta de color), Anotaciones, Fecha última actualización.
  Búsqueda en todos los campos y filtro por caja.
- **Agregar, editar, archivar, restaurar y eliminar** procesos (clic en una fila abre la
  edición). Validación: el radicado y la pareja caja + número no se repiten dentro de la pestaña.
  Los **poderes** se pueden **promover** a proceso institucional o particular.
- **Registro de llamadas** desde un proceso (fecha, detalles), con su propia pestaña, edición,
  borrado e impresión del listado.
- **Tareas** pendientes y completadas (marcar, desmarcar, borrar).
- **Comparador de estados** (vista Principal): elige el juzgado, la app lista sus PDF ordenados
  por la fecha del nombre del archivo (formatos `25 DE NOVIEMBRE DE 2026` y `1-12-2026`), y
  "Comparar" extrae los radicados del PDF (también los escritos en grupos con guiones, como
  `99999-40-03-001-2025-00123-00`) y muestra los que coinciden con procesos activos. Botones
  "Abrir PDF" (visor del sistema) e "Ir a la Web".
- **Historial de coincidencias** con totales (hoy, 7 días, 30 días, juzgados, archivos),
  búsqueda y filtro por juzgado.
- **Búsqueda web automática** ("Ir a la Web"/botón del globo): abre Chrome con Selenium en el
  portal público de publicaciones procesales y elige departamento, municipio y despacho
  configurados en `config.json`. Requiere Chrome; Selenium Manager descarga el driver. No forma
  parte de la demo (necesita departamento y municipio reales).
- **Configuración:** carpeta de estados, crear cajas, crear tipos de estado con color, y tarjeta
  "Almacenamiento" que dice si se usa SQLite local o Supabase (con "Cerrar sesión" en Supabase).
- **Funciona sin internet** en modo local: las fuentes (Poppins y Material Icons) van incluidas.

### Almacenamiento (dos modos, misma interfaz)

- **Local (por defecto):** SQLite en `gestor.db`, junto a `app.py` o al `.exe`. La primera vez se
  crea y se llena con datos ficticios (`backend/storage/semilla_demo.json`: 35 procesos, 8
  llamadas, 6 tareas, 10 cajas, 6 tipos de estado, 6 coincidencias). Con `GESTOR_DEMO=0` se crea
  vacía. No necesita configuración ni cuenta.
- **Supabase (opcional):** si el `.env` trae `SUPABASE_URL` y `SUPABASE_ANON_KEY`, la app usa
  Supabase y muestra una pantalla de inicio de sesión (Supabase Auth, correo y contraseña). Base
  **cerrada**: RLS activado en las 7 tablas, el rol `anon` no tiene permisos, y solo los usuarios
  que el administrador agrega a la tabla `miembros` pueden leer o escribir; un usuario sin acceso
  ve "Tu usuario no tiene acceso a esta base de datos". La app nunca usa la clave `service_role`.
  El esquema está en `supabase/migrations/`, y `supabase/seed.sql` trae los mismos datos
  ficticios (opcional).
- Ambos modos pasan la misma batería de pruebas de contrato (`tests/contrato_almacen.py`).

### Variables (`.env` junto a `app.py` o al `.exe`; ver `.env.example`)

| Variable | Para qué |
|---|---|
| `SUPABASE_URL`, `SUPABASE_ANON_KEY` | Activan el modo Supabase (clave pública, nunca `service_role`). |
| `GESTOR_ESTADOS_DIR` | Carpeta de los PDF de estados, una subcarpeta por juzgado. Solo al crear `config.json`; luego se cambia en Configuración. Por defecto: `demo/estados/`. |
| `GESTOR_DEMO` | `0` crea la base SQLite vacía (solo en una base nueva). |
| `GESTOR_DATA_DIR` | (variable de entorno del sistema, no del `.env`) carpeta de `config.json`, `gestor.db` y `.env`. |

`config.json` (se crea solo) guarda la carpeta de estados, los juzgados (nombre visible → nombre
oficial del despacho) y `busqueda_web` (departamento y municipio para la búsqueda automática).

### Instalación propia (Self-hosting) — comandos reales

Requisitos: Python 3.12, Git, Chrome o Edge. Windows 10/11 (también Linux).

```bash
git clone https://github.com/y0ner/gestor-judicial.git
cd gestor-judicial
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Pruebas: `pip install -r requirements-dev.txt` y `python -m pytest` (112 pasan; 18 se saltan
porque necesitan un Supabase local).

Modo Supabase (tu propio proyecto):
1. Crea un proyecto en Supabase.
2. Authentication → Sign In / Providers: desactiva "Allow new users to sign up".
3. Aplica el esquema: `supabase link --project-ref <ref>` y `supabase db push` (CLI de
   Supabase), o pega `supabase/migrations/20261203012304_esquema_inicial.sql` en el SQL Editor.
4. Opcional: datos ficticios con `supabase/seed.sql` (SQL Editor).
5. Authentication → Users → Add user (correo y contraseña) y, en el SQL Editor:
   `insert into public.miembros (user_id) select id from auth.users where email = 'correo@ejemplo.com';`
6. Copia `.env.example` como `.env` y llena `SUPABASE_URL` y `SUPABASE_ANON_KEY`
   (Project Settings → API, clave publishable/anon).
7. Abre la app: pide iniciar sesión.

Probar contra un Supabase local (Docker): `supabase start`, `supabase db reset` (aplica migración y
semilla), crear un usuario y agregarlo a `miembros`, y correr
`python -m pytest tests/test_almacen_supabase.py` con `SUPABASE_TEST_URL`,
`SUPABASE_TEST_ANON_KEY`, `SUPABASE_TEST_EMAIL` y `SUPABASE_TEST_PASSWORD`.

Compilar el `.exe` (en Windows; PyInstaller no compila para otro sistema):

```bash
pip install -r requirements-dev.txt
pyinstaller --noconfirm GestorJudicial.spec
```

Sale en `dist/GestorJudicial/GestorJudicial.exe` (carpeta de ~126 MB). Incluye la interfaz, la
semilla y los PDF de demostración; `config.json`, `gestor.db` y el `.env` (si lo pones) van junto
al `.exe`.

### Stack y arquitectura

- Python 3.12 · Eel 0.18.2 (interfaz HTML/CSS/JS en `web/`, sin frameworks) · pypdf 7.2.0 ·
  Selenium 4.54.0 · python-dotenv 1.2.4 · supabase-py 2.34.1 (solo modo Supabase) ·
  SQLite (biblioteca estándar) · PyInstaller 6.22.3 · pytest 9.2.0 · fpdf2 2.9.0 (solo genera
  los PDF de demostración).
- `app.py`: API de Eel (respuestas `{success, data, message}`).
- `backend/services/`: traduce entre la interfaz y el almacenamiento; caché en memoria.
- `backend/storage/`: contrato `Almacen` (`base.py`), `sqlite.py`, `supabase.py`, `hojas.py`.
- `backend/utils/`: configuración, rutas, PDF (fechas, radicados), historial.
- `autos/autonomo.py`: búsqueda web con Selenium.
- `tools/generar_estados_demo.py` (PDF ficticios) y `tools/semilla_a_sql.py` (`seed.sql`).
- `demo/estados/`: 8 PDF de estados ficticios (4 por juzgado), con la franja "DOCUMENTO FICTICIO
  DE DEMOSTRACIÓN".

### Privacidad

- Modo local: todo queda en el equipo (`gestor.db`, `config.json`). Sin cuentas, analítica ni
  telemetría. Las fuentes van incluidas; no se piden recursos a CDN.
- Salidas a internet solo si las pides: la búsqueda web automática (abre el portal público) y,
  en modo Supabase, tu propio proyecto.
- Todos los nombres, radicados (empiezan por `99999`, un código de municipio que no existe),
  juzgados y PDF del repositorio son ficticios.

### Capturas (rutas fijas, 1366×768, tomadas con Chrome headless sobre la app con la semilla)

- `docs/screenshots/feature-graphic.png` (1280×640) arriba, ancho 820.
- Después, en filas de 2 con ancho 410: `1.png` listado de procesos (Institucionales) ·
  `2.png` comparador con 3 coincidencias en un PDF de estado · `3.png` edición de un proceso ·
  `4.png` registro de llamadas · `5.png` tareas · `6.png` historial de coincidencias con totales ·
  `7.png` configuración con la tarjeta de almacenamiento.
- Pie: "Screenshots taken with headless Chrome at 1366×768 using the fictitious demo data."
- Ícono del encabezado: `icono.png` (raíz, 256 px), ancho 96.

### Licencias de terceros (sección "License")

- Código: MIT.
- Poppins (`web/fonts/`): SIL Open Font License 1.1 (`web/fonts/OFL-Poppins.txt`).
- Material Icons (`web/fonts/`): Apache License 2.0 (`web/fonts/LICENSE-MaterialIcons.txt`).
- Dependencias: Eel (MIT), pypdf (BSD-3-Clause), Selenium (Apache-2.0), python-dotenv
  (BSD-3-Clause), supabase-py (MIT). Herramientas de desarrollo: pytest (MIT), fpdf2
  (LGPL-3.0, solo para generar los PDF de demo; no va en la app), PyInstaller (GPL-2.0 con
  excepción que permite distribuir el ejecutable con cualquier licencia).
- La app no está afiliada a la Rama Judicial; el portal de búsqueda es un sitio público externo.

### Cómo se construyó (sección "How it was built")

Un agente jefe (Claude Code) separó el almacenamiento detrás de un contrato con pruebas, escribió
los briefs, revisó cada PR, probó la app real (Eel + Chrome headless, Supabase local en Docker) y
tomó las capturas. Agentes de Gemini implementaron cada tarea en su propia rama y git worktree
(SQLite, PDF y bot, Supabase y login, este README), cada una revisada por pull request
(`docs/agentes/briefs/`).

## Archivos permitidos

- `README.md` (reemplaza el actual), `README.es.md` (**nuevo**), `CONTRIBUTING.md` (**nuevo**),
  `CHANGELOG.md` (**nuevo**, formato Keep a Changelog).

## Qué hacer

1. **README.md** (inglés), estructura:
   - Encabezado HTML centrado: ícono, `<h2>Gestor Judicial</h2>`, `<h4>` con la frase, las 3
     insignias, `English · <a href="README.es.md">Español</a>`, barra de anclas separada por
     `&bull;` (Screenshots · Features · Storage modes · Self-hosting · Privacy · Contributing ·
     License), segunda barra (Website · Changelog · Contact) y
     "Current version: <strong>1.0.0</strong> &mdash; release notes" (enlace a `CHANGELOG.md`).
   - El aviso `> [!NOTE]` justo después del encabezado.
   - `## Screenshots` · `## About` · `## Features` (tabla Function | Details como la del
     evaluador) · `## Storage modes` · `## Self-hosting` (requisitos, ejecutar, variables,
     Supabase propio, pruebas, compilar el `.exe`) · `## Privacy` · `## Tech stack &
     architecture` · `## How it was built` · `## Contributing` · `## License`.
2. **README.es.md**: misma estructura y contenido, traducción natural (anclas en español).
3. **CONTRIBUTING.md** (en inglés, breve): cómo correr la app y las pruebas, reglas
   (datos ficticios con radicados `99999`, nunca claves ni `.env`, la API de Eel no cambia, toda
   implementación de almacenamiento pasa `tests/contrato_almacen.py`, commits en español
   descriptivos), cómo regenerar los PDF de demo (`python tools/generar_estados_demo.py`) y
   `seed.sql` (`python tools/semilla_a_sql.py`).
4. **CHANGELOG.md** `## [1.0.0] - 2026-12-02` (primera versión pública, comparada con la versión
   privada anterior):
   - Added: almacenamiento SQLite local con datos de demostración; modo Supabase con
     migraciones, RLS cerrado e inicio de sesión; PDF de estados ficticios; lectura de radicados
     escritos en grupos; fuentes incluidas para uso sin internet; `GESTOR_DEMO`; pruebas
     automáticas (contrato de almacenamiento, servicios, PDF, bot).
   - Changed: la hoja de cálculo en la nube se reemplazó por una capa de almacenamiento
     intercambiable; `undetected-chromedriver` → Selenium 4 con Selenium Manager; PyMuPDF →
     pypdf (licencias compatibles con MIT); departamento y municipio de la búsqueda web salen de
     `config.json`.
   - Fixed: restaurar un archivado movía el proceso en sentido contrario; promover un poder
     actualizaba otra fila; abrir un PDF con espacios en el nombre fallaba (y se ejecutaba por
     shell); la línea de la pestaña activa tachaba el texto; "Cerrar sesión" se veía en modo
     local; `GESTOR_ESTADOS_DIR` del `.env` se ignoraba en el primer arranque.
5. Comprueba que cada ancla coincide con su encabezado (GitHub: minúsculas, espacios → `-`,
   quita `&` y signos; las tildes se conservan).

## Criterios de aceptación

- [ ] `git diff --stat dev` solo muestra los 4 archivos permitidos.
- [ ] `grep -nP "[\x{1F300}-\x{1FAFF}\x{2600}-\x{27BF}]" README*.md CONTRIBUTING.md CHANGELOG.md` sin resultados.
- [ ] `grep -niE "capsule-render|komarev|visitor|for-the-badge|download" README*.md` sin resultados
      (salvo la palabra "download" dentro del aviso "no downloadable build").
- [ ] `grep -n "TODO\|lorem\|example.com" README*.md CONTRIBUTING.md CHANGELOG.md` sin
      resultados (en el paso 5 de Supabase usa `correo@ejemplo.com`).
- [ ] Las rutas de imágenes y enlaces internos existen en el repo.

## Qué revisa el jefe

Que no invente funciones ni números, que el aviso se vea arriba, que las anclas funcionen y que
se vea bien en GitHub (claro y oscuro).
