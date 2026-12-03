# Contributing to Gestor Judicial

Thank you for contributing. This repository is a public demonstration of a desktop application, so please follow the rules below to keep demo data synthetic, keys and secrets out of Git, and interfaces consistent.

## Local setup

Requires Python 3.12, Git, and Google Chrome or Microsoft Edge.

```bash
git clone https://github.com/y0ner/gestor-judicial.git
cd gestor-judicial
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

Run the app in local SQLite mode (with fictitious demo data):

```bash
python app.py
```

## Running tests

Run the offline test suite:

```bash
python -m pytest
```

112 tests pass offline; 18 Supabase integration tests are skipped unless a local Supabase instance is running.

To run the full Supabase integration tests (requires Docker and the Supabase CLI):

```bash
supabase start
supabase db reset
```

Create a test user in local Supabase Auth, add its `user_id` to `public.miembros`, and run:

```bash
python -m pytest tests/test_almacen_supabase.py
```

with `SUPABASE_TEST_URL`, `SUPABASE_TEST_ANON_KEY`, `SUPABASE_TEST_EMAIL`, and `SUPABASE_TEST_PASSWORD` defined in your environment.

## Repository rules

- **Fictitious data only:** Never add real client names, lawyers, courts, cities, phone numbers, emails, or real case numbers. Sample case numbers (`radicados`) must have 23 digits starting with `99999` (a non-existent municipality code), matching [`backend/storage/semilla_demo.json`](backend/storage/semilla_demo.json).
- **No secrets or keys:** Never commit API keys, tokens, real Supabase project URLs, Google service account files, `.env` files, or any reference to the Supabase `service_role` key.
- **Stable Eel API:** Do not break the Eel endpoints in [`app.py`](app.py), their `{success, data, message}` payloads, or the expected UI column names.
- **Storage contract:** Any storage backend in [`backend/storage/`](backend/storage/) must implement [`Almacen`](backend/storage/base.py) and pass the full contract suite in [`tests/contrato_almacen.py`](tests/contrato_almacen.py).
- **Code quality and tests:** Submit complete code with no unfinished placeholders, stub methods, or silenced errors (`except: pass` is not allowed; log intentionally ignored errors with `print`). New logic must include tests under `tests/`.
- **Language and commits:** Keep UI strings, code comments, new identifiers, and commit messages in Spanish, using clear descriptive commits (for example, `Agrega ...` or `Corrige ...`).

## Regenerating demo assets

If you update [`backend/storage/semilla_demo.json`](backend/storage/semilla_demo.json), regenerate both derived demo files and commit them together:

- **Demo court status PDFs (`demo/estados/`):**
  ```bash
  python tools/generar_estados_demo.py
  ```
- **Supabase demo seed SQL (`supabase/seed.sql`):**
  ```bash
  python tools/semilla_a_sql.py
  ```

## Pull requests

1. Branch from `dev` and keep changes focused on a single task.
2. Verify that `python -m pytest` passes without weakening existing assertions.
3. Open a pull request against `dev` and complete [`.github/pull_request_template.md`](.github/pull_request_template.md).
