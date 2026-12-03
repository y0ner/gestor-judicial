<div align="center">
  <img src="icono.png" alt="Gestor Judicial" width="96" />
  <h2>Gestor Judicial</h2>
  <h4>Desktop app for managing court cases, client calls and tasks, that cross-checks the case numbers (radicados) published in court status PDFs ("estados") against your active cases.</h4>

  <p>
    <a href="https://github.com/y0ner/gestor-judicial/releases"><img src="https://img.shields.io/github/v/release/y0ner/gestor-judicial?label=Release" alt="Release" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/y0ner/gestor-judicial" alt="License" /></a>
    <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12" /></a>
  </p>

  <p>English · <a href="README.es.md">Español</a></p>

  <p>
    <a href="#screenshots">Screenshots</a> &bull;
    <a href="#features">Features</a> &bull;
    <a href="#storage-modes">Storage modes</a> &bull;
    <a href="#self-hosting">Self-hosting</a> &bull;
    <a href="#privacy">Privacy</a> &bull;
    <a href="#contributing">Contributing</a> &bull;
    <a href="#license">License</a>
  </p>

  <p>
    <a href="https://gestor-judicial.vercel.app">Website</a> &bull;
    <a href="CHANGELOG.md">Changelog</a> &bull;
    <a href="https://www.linkedin.com/in/yoner-isaza-3b6165400">Contact</a>
  </p>

  <p>Current version: <strong>1.0.0</strong> &mdash; <a href="CHANGELOG.md">release notes</a></p>
</div>

> [!NOTE]
> This repository is a public demo with fictitious data. There is no downloadable build. For an official installation, contact me ([GitHub @y0ner](https://github.com/y0ner) / [LinkedIn](https://www.linkedin.com/in/yoner-isaza-3b6165400)). Or build it yourself: see [Self-hosting](#self-hosting).

## Screenshots

<p align="center">
  <img src="docs/screenshots/feature-graphic.png" alt="Gestor Judicial overview" width="820" />
</p>

<p align="center">
  <img src="docs/screenshots/1.png" alt="Case list under the Institucionales tab" width="410" />
  <img src="docs/screenshots/2.png" alt="Court status comparator with 3 matches in a status PDF" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/3.png" alt="Case editing modal" width="410" />
  <img src="docs/screenshots/4.png" alt="Client call log" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/5.png" alt="Pending and completed tasks" width="410" />
  <img src="docs/screenshots/6.png" alt="Match history with summary totals" width="410" />
</p>

<p align="center">
  <img src="docs/screenshots/7.png" alt="Application settings with Storage card" width="410" />
</p>

<p align="center">
  <em>Screenshots taken with headless Chrome at 1366×768 using the fictitious demo data.</em>
</p>

## About

Gestor Judicial started as a private day-to-day desktop tool in a law office to track court cases, client follow-up calls, pending tasks, and daily court status PDFs ("estados"). This repository is the public edition, preloaded with completely fictitious data (sample case numbers begin with `99999`, a non-existent municipality code, and the sample courts are `Juzgado 01 Civil Municipal` and `Juzgado 02 de Familia`).

Built with Python 3.12 and [Eel](https://github.com/python-eel/Eel), the app is designed for Windows 10/11 and also runs on Linux. Eel opens the interface in Chrome or Edge in app mode (or falls back to the system default browser if neither is available). In local mode it runs completely offline with bundled fonts and local SQLite storage. Project overview: [gestor-judicial.vercel.app](https://gestor-judicial.vercel.app).

## Features

| Function | Details |
|---|---|
| **Case list** | Five tabs: `Institucionales`, `Particulares`, `Poderes`, `Archivados`, and `Llamadas`. Columns: `No.`, `CAJA`, `NOMBRE`, `TIPO DE PROCESO`, `RADICADO` (23 digits with one-click copy), `ESTADO ACTUAL` (color-coded status badge), `ANOTACIONES`, and `FECHA ÚLT.` (last update). Includes full-field search and filtering by box (`Caja`). |
| **Case management** | Add, edit (click any table row), archive, restore, and permanently delete cases. Validation prevents duplicate `RADICADO` values or duplicate `(CAJA, No.)` pairs within the same tab. Records in `Poderes` can be promoted to `Institucionales` or `Particulares`. |
| **Call log** | Log client calls directly from a case with timestamp and details, view all records in the `Llamadas` tab, edit or delete entries, filter by box or search query, and print the call list. |
| **Task board** | Manage `Tareas Pendientes` and `Tareas Completadas`: create tasks, check or uncheck items to move them between lists, and delete tasks. |
| **Court status comparator** | In the `Principal` view, select a court to list its PDFs sorted descending by filename date (`DD DE MES DE YYYY` and `D-M-YYYY` patterns). Clicking `Comparar` extracts 23-digit case numbers (including grouped formats with hyphens, spaces, or dots such as `99999-40-03-001-2025-00123-00`) and matches them against active cases (`Institucionales` and `Particulares`). Includes `Abrir PDF` (opens in the system PDF viewer) and `Ir a la Web`. |
| **Match history** | Every PDF match is recorded in `Historial` with summary cards (`Total Coincidencias`, `Hoy`, `Últimos 7 días`, `Últimos 30 días`, `Juzgados`, and `Archivos`), text search, and a court filter dropdown. |
| **Web search automation** | `Ir a la Web` (or the globe button) opens Chrome with Selenium on the external public judicial publications portal and selects the department, municipality, and official court name (`nombre_oficial_despacho`) defined in `config.json`. Requires Chrome; Selenium Manager provides the browser driver automatically. Excluded from the offline demo because it requires a real department and municipality. |
| **Settings and offline use** | Select the court status PDF folder, create boxes (`Cajas`), create color-coded status tags (`Tipos de estado`), and view the active backend in the `Almacenamiento` card (showing `Cerrar sesión` in Supabase mode). Bundled `Poppins` and `Material Icons` fonts allow local mode to run with no internet access. |

## Storage modes

The backend exposes a single [`Almacen`](backend/storage/base.py) contract so the UI and service layer behave identically regardless of where data is stored:

- **Local mode (default):** Uses SQLite in `gestor.db` alongside `app.py` (or the `.exe`). On first launch, if the database does not exist, it is created and seeded from [`backend/storage/semilla_demo.json`](backend/storage/semilla_demo.json) with 35 cases, 8 calls, 6 tasks, 10 boxes, 6 status types, and 6 history matches. Setting `GESTOR_DEMO=0` initializes an empty database instead. Requires no account or external configuration.
- **Supabase mode (optional):** Activated when `.env` defines `SUPABASE_URL` and `SUPABASE_ANON_KEY`. Startup displays a Supabase Auth login screen (email and password) before loading any data. The schema uses a closed-access security model: Row Level Security (RLS) is enabled on all 7 tables, the `anon` role has no privileges, and only users explicitly added by an administrator to `public.miembros` can read or write data (unauthorized accounts see *"Tu usuario no tiene acceso a esta base de datos"*). The app never uses the `service_role` key. Schema migrations live in [`supabase/migrations/`](supabase/migrations/), with optional demo data in [`supabase/seed.sql`](supabase/seed.sql).

Both storage implementations pass the same contract test suite in [`tests/contrato_almacen.py`](tests/contrato_almacen.py).

## Self-hosting

### Requirements

- **Python 3.12**
- **Git**
- **Google Chrome** or **Microsoft Edge** (used by Eel for the app window; Chrome is also required for the Selenium web search bot)
- **OS:** Windows 10/11 (primary target) or Linux

### Run from source

```bash
git clone https://github.com/y0ner/gestor-judicial.git
cd gestor-judicial
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Without a `.env` file, the app runs in local SQLite mode with the fictitious demo dataset and demo PDFs in `demo/estados/`.

### Environment variables and `config.json`

Create a `.env` file next to `app.py` (or next to `GestorJudicial.exe`) starting from [`.env.example`](.env.example):

| Variable | Purpose |
|---|---|
| `SUPABASE_URL`, `SUPABASE_ANON_KEY` | Enable Supabase mode and login screen (use the public/publishable anon key, never `service_role`). |
| `GESTOR_ESTADOS_DIR` | Root folder for court status PDFs (one subfolder per court). Applied only when `config.json` is first created; editable later in Settings. Defaults to `demo/estados/`. |
| `GESTOR_DEMO` | Set to `0` to create an empty local SQLite database without demo data (applies only to a new database). |
| `GESTOR_DATA_DIR` | System environment variable (not read from `.env`) that overrides the directory where `config.json`, `gestor.db`, and `.env` are stored. |

`config.json` is generated automatically on first run. It stores `estados_folder`, `juzgados` (display name to `nombre_oficial_despacho` mapping), and `busqueda_web` (`departamento` and `municipio` for the automated portal search).

### Supabase setup (your own project)

1. Create a new project in Supabase.
2. In **Authentication -> Sign In / Providers**, disable **"Allow new users to sign up"**.
3. Apply the database schema: run `supabase link --project-ref <ref>` and `supabase db push` via the Supabase CLI, or paste [`supabase/migrations/20261203012304_esquema_inicial.sql`](supabase/migrations/20261203012304_esquema_inicial.sql) into the SQL Editor.
4. *(Optional)* Populate the fictitious demo dataset by running [`supabase/seed.sql`](supabase/seed.sql) in the SQL Editor.
5. In **Authentication -> Users -> Add user**, create a user (email and password), then grant database access in the SQL Editor:
   ```sql
   insert into public.miembros (user_id)
   select id from auth.users where email = 'correo@ejemplo.com';
   ```
6. Copy [`.env.example`](.env.example) to `.env` alongside `app.py` (or the `.exe`) and fill in `SUPABASE_URL` and `SUPABASE_ANON_KEY` (**Project Settings -> API**, publishable/anon key).
7. Launch the app; it will prompt you to sign in.

### Running tests

Install development dependencies and run the test suite:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Offline, **112** tests pass and **18** integration tests are skipped because they require a local Supabase instance.

To run the integration tests against local Supabase (requires Docker and the Supabase CLI):

1. Start local Supabase and apply the migration and seed:
   ```bash
   supabase start
   supabase db reset
   ```
2. Create a local test user and insert its `user_id` into `public.miembros`.
3. Run the Supabase test module with `SUPABASE_TEST_URL`, `SUPABASE_TEST_ANON_KEY`, `SUPABASE_TEST_EMAIL`, and `SUPABASE_TEST_PASSWORD` set:
   ```bash
   python -m pytest tests/test_almacen_supabase.py
   ```

### Building the Windows executable (`.exe`)

PyInstaller builds only for the host operating system, so packaging the `.exe` must be run on Windows:

```bash
pip install -r requirements-dev.txt
pyinstaller --noconfirm GestorJudicial.spec
```

The output folder is created at `dist/GestorJudicial/GestorJudicial.exe` (~126 MB). It bundles the web UI, `semilla_demo.json`, and the demo PDFs; `config.json`, `gestor.db`, and `.env` (if used) live next to the `.exe`.

## Privacy

- **Local mode:** Everything stays on your device (`gestor.db` and `config.json`). There are no accounts, analytics, or telemetry. Fonts (`Poppins` and `Material Icons`) are bundled locally so the UI makes zero external CDN requests.
- **User-initiated network traffic only:** Outbound requests happen solely when you click **Ir a la Web** (opens the external public court publications portal via Selenium) or when you configure Supabase mode to connect to your own Supabase project.
- **Fictitious repository data:** All person names, 23-digit case numbers (prefixed with `99999`, a non-existent municipality code), courts, and sample PDFs in this repository are fictitious.

## Tech stack & architecture

- **Runtime & libraries:** Python 3.12 · Eel 0.18.2 (vanilla HTML/CSS/JS UI in `web/`, no frontend framework) · pypdf 7.2.0 · Selenium 4.54.0 · python-dotenv 1.2.4 · supabase-py 2.34.1 (Supabase mode only) · SQLite (`sqlite3`, standard library).
- **Development & packaging:** PyInstaller 6.22.3 · pytest 9.2.0 · fpdf2 2.9.0 (dev script only, generates demo PDFs).
- [`app.py`](app.py): Eel backend entry point exposing UI operations with `{success, data, message}` responses.
- [`backend/services/`](backend/services/): Service layer translating between UI column formats and storage records, with an in-memory cache.
- [`backend/storage/`](backend/storage/): Abstract `Almacen` contract (`base.py`), `SqliteAlmacen` (`sqlite.py`), `SupabaseAlmacen` (`supabase.py`), and tab/column definitions (`hojas.py`).
- [`backend/utils/`](backend/utils/): Configuration (`config_manager.py`), dev/PyInstaller path resolution (`rutas.py`), PDF date and case-number extraction (`file_handler.py`), and match history (`database.py`).
- [`autos/autonomo.py`](autos/autonomo.py): Selenium web search bot for the external public publications portal.
- [`tools/`](tools/): Developer utilities [`generar_estados_demo.py`](tools/generar_estados_demo.py) (generates the fictitious PDFs) and [`semilla_a_sql.py`](tools/semilla_a_sql.py) (generates `supabase/seed.sql`).
- `demo/estados/`: 8 fictitious court status PDFs (4 per demo court), each stamped with `"DOCUMENTO FICTICIO DE DEMOSTRACIÓN - Gestor Judicial"`.

## How it was built

A chief agent (Claude Code) decoupled persistence behind the `Almacen` contract with shared contract tests, wrote the scoped implementation briefs in [`docs/agentes/briefs/`](docs/agentes/briefs/), reviewed every pull request, verified the live application (Eel with headless Chrome and local Supabase in Docker), and captured the screenshots. Gemini agents implemented each scoped task in an isolated branch and git worktree (local SQLite storage, PDF comparator and Selenium bot, Supabase adapter and login UI, and this documentation), with every change reviewed via pull request.

## Contributing

Contributions are welcome. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request for test commands, repository rules (fictitious `99999` case numbers only, no secrets or `.env`, stable Eel API, and storage contract compliance), and asset generation scripts.

## License

- **Code:** [MIT License](LICENSE).
- **Bundled fonts:** Poppins under the [SIL Open Font License 1.1](web/fonts/OFL-Poppins.txt); Material Icons under the [Apache License 2.0](web/fonts/LICENSE-MaterialIcons.txt).
- **Runtime dependencies:** Eel (MIT), pypdf (BSD-3-Clause), Selenium (Apache-2.0), python-dotenv (BSD-3-Clause), supabase-py (MIT).
- **Development tools:** pytest (MIT), fpdf2 (LGPL-3.0, used only to generate the demo PDFs and not shipped in the app), PyInstaller (GPL-2.0 with bootloader exception permitting distribution of the compiled executable under any license).
- **Disclaimer:** This application is not affiliated with the Rama Judicial; the automated web search interacts with an external public website.
