# Brief GJ-02 · PDF de estados de demostración, lectura de PDF y bot con Selenium

- **Rama:** `feat/pdf-y-bot` · **Worktree:** `../worktrees/gestor-judicial-feat-pdf-y-bot`
- **Lee primero:** `AGENTS.md`, `backend/utils/file_handler.py`, `autos/autonomo.py`,
  `backend/utils/config_manager.py` (`JUZGADOS_DEMO`, `carpeta_estados_por_defecto`) y la
  sección `estados_demo` de `backend/storage/semilla_demo.json`.
- **Objetivo:** que la comparación de PDF se vea funcionando con PDF ficticios incluidos en el
  repo, que la lectura de radicados y fechas tenga pruebas, y que el bot use Selenium normal
  (licencia Apache-2.0) en vez de `undetected-chromedriver` (GPL-3.0), que ya no está.

## Contexto (por qué)

- La vista Principal lista los PDF de `<carpeta de estados>/<juzgado>/`, ordenados por la
  fecha que trae el nombre (`extraer_fecha_de_nombre_archivo`), y "Comparar" extrae los
  números de 23 dígitos del PDF (`extraer_radicados_de_pdf`, ya usa `pypdf`) y los cruza con
  los procesos activos. Por defecto la carpeta es `demo/estados/` del repo.
- `semilla_demo.json → estados_demo` describe 8 PDF: `juzgado`, `despacho`, `archivo`
  (nombre exacto del archivo), `fecha` y `filas` (radicado, clase, demandante, demandado,
  actuación). Algunos radicados coinciden a propósito con procesos de la semilla.
- `abrir_archivo_os` usa `os.system(f"xdg-open {ruta}")`: falla con espacios en el nombre
  (todos los PDF los tienen) y permite inyectar comandos.
- `autos/autonomo.py` importa `undetected_chromedriver` (ya no es dependencia) y lee la
  versión de Chrome del registro de Windows. Selenium 4 trae Selenium Manager, que descarga
  el driver correcto solo.

## Archivos permitidos

- `tools/generar_estados_demo.py` (**nuevo**)
- `demo/estados/**/*.pdf` (**nuevos**, generados por tu script)
- `backend/utils/file_handler.py`
- `autos/autonomo.py`
- `tests/test_file_handler.py` (**nuevo**)
- `tests/test_estados_demo.py` (**nuevo**)
- `tests/test_autonomo.py` (**nuevo**)

## Qué hacer

1. `tools/generar_estados_demo.py` con `fpdf2` (ya instalado; `from fpdf import FPDF`):
   - Lee `estados_demo` de la semilla y escribe cada PDF en
     `demo/estados/<juzgado>/<archivo>` (crea las carpetas). Sin argumentos usa esas rutas;
     acepta `--salida <carpeta>` para las pruebas.
   - Página carta horizontal. Encabezado: el `despacho`, "ESTADO No. NNN" (sale del nombre del
     archivo) y la fecha en español ("25 de noviembre de 2026"). Debajo, una **franja visible**
     "DOCUMENTO FICTICIO DE DEMOSTRACIÓN - Gestor Judicial". Tabla con columnas No., Radicado,
     Clase de proceso, Demandante, Demandado, Actuación; el radicado completo de 23 dígitos en
     una sola línea (fuente monoespaciada), filas con alto suficiente y texto que no se sale.
     Pie con número de página.
   - **No uses** logos, escudos ni los nombres "Rama Judicial" o "Consejo Superior": el PDF no
     debe parecer un documento oficial real.
   - Fuente con tildes y ñ: usa una fuente TTF del sistema si existe
     (`/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` y `DejaVuSansMono.ttf`) y, si no, las
     fuentes base de fpdf2 transliterando con `unicodedata`. Determinista: mismos datos → mismo
     contenido (fija `creation_date`).
   - Ejecútalo (`.venv/bin/python tools/generar_estados_demo.py`) y haz commit de los 8 PDF.
2. `backend/utils/file_handler.py`:
   - `extraer_radicados_de_pdf`: además de `\b[0-9]{23}\b`, reconoce un radicado partido por
     espacios, guiones o puntos en grupos (p. ej. `99999-40-03-001-2025-00123-00`) y lo
     normaliza a 23 dígitos. No debe juntar dos números distintos de una misma fila.
   - `abrir_archivo_os`: `subprocess.Popen(["xdg-open", ruta])` / `["open", ruta]` y
     `os.startfile` en Windows, sin shell.
   - Quita imports que no se usan. No cambies los nombres ni las firmas públicas.
3. `autos/autonomo.py`:
   - `from selenium import webdriver`; `webdriver.Chrome(options=...)` (Selenium Manager);
     quita `get_chrome_version` y `undetected_chromedriver`.
   - `main()` lee `sys.argv[1:4]` = despacho, departamento, municipio (ya llegan así desde
     `iniciar_bot_autonomo_logic`). Si departamento o municipio están vacíos, no los selecciona
     y avisa con `print` y notificación ("Configura departamento y municipio en config.json").
   - `mostrar_notificacion`: el toast de PowerShell solo si `sys.platform == "win32"`
     (escapando comillas); en otros sistemas, `notify-send` si existe, si no `print`.
   - Separa la lógica que no necesita navegador en funciones puras que puedas probar
     (p. ej. `construir_xpath_opcion(texto)` que escape comillas simples con `concat()`).
4. Pruebas (corre solo tus archivos de prueba):
   - `tests/test_file_handler.py`: fechas de nombre de archivo (los 3 patrones, meses en
     mayúsculas/minúsculas, fecha inválida → `(0,0,0)`, sin fecha → `(0,0,0)`); orden de
     `listar_archivos_pdf_logic` (más reciente primero) usando `tmp_path`; extracción de un PDF
     generado al vuelo con fpdf2 (con radicados normales, partidos por guiones y uno de 22 o
     24 dígitos que NO debe salir); `abrir_archivo_os` con `subprocess.Popen` simulado
     (`monkeypatch`) y ruta con espacios.
   - `tests/test_estados_demo.py`: genera los PDF en `tmp_path` con el script y comprueba que
     de cada uno se extraen **exactamente** los radicados de sus `filas`; que los PDF de
     `demo/estados/` existen para los 8 archivos; y que `listar_archivos_pdf_logic` con la
     carpeta del repo devuelve los 4 de cada juzgado en orden de fecha descendente.
   - `tests/test_autonomo.py`: `construir_xpath_opcion` con y sin comillas; `main()` sin
     argumentos no abre el navegador (simula `webdriver.Chrome` y verifica que no se llamó).

## Criterios de aceptación

- [ ] Los 8 PDF existen en `demo/estados/Juzgado 01 Civil Municipal/` y
      `demo/estados/Juzgado 02 de Familia/` y se ven bien (tú no puedes verlos: el jefe los
      revisará como imagen; cuida márgenes y que nada se corte).
- [ ] `.venv/bin/python -m pytest tests/test_file_handler.py tests/test_estados_demo.py tests/test_autonomo.py` en verde.
- [ ] `grep -rn "undetected\|fitz\|os.system" backend autos tools` no devuelve nada.
- [ ] `grep -rni "rama judicial\|consejo superior" tools demo` no devuelve nada.
- [ ] No tocaste archivos fuera de la lista.

## Qué se probará en el entorno real (lo hace el humano)

En la vista Principal, elegir cada juzgado, abrir un PDF (botón del sistema) y "Comparar":
deben salir las coincidencias y quedar en Historial. En Windows con Chrome, el botón de
búsqueda web abre el portal y elige el despacho (requiere departamento y municipio en
`config.json`).
