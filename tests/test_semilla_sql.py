"""Pruebas para tools/semilla_a_sql.py y supabase/seed.sql."""

import json
from pathlib import Path
import re
import subprocess
import sys

from tools.semilla_a_sql import generar_sql, generar_sql_desde_archivo

RAIZ = Path(__file__).resolve().parent.parent
RUTA_SEMILLA_JSON = RAIZ / "backend" / "storage" / "semilla_demo.json"
RUTA_SEED_SQL = RAIZ / "supabase" / "seed.sql"


def test_generacion_determinista_e_igual_a_seed_sql(tmp_path):
    assert RUTA_SEED_SQL.exists(), "Falta supabase/seed.sql; ejecute tools/semilla_a_sql.py."

    sql_uno = generar_sql_desde_archivo(RUTA_SEMILLA_JSON)
    sql_dos = generar_sql_desde_archivo(RUTA_SEMILLA_JSON)
    assert sql_uno == sql_dos

    contenido_repo = RUTA_SEED_SQL.read_text(encoding="utf-8")
    assert sql_uno == contenido_repo

    salida_cli = tmp_path / "seed_cli.sql"
    resultado = subprocess.run(
        [
            sys.executable,
            str(RAIZ / "tools" / "semilla_a_sql.py"),
            "--salida",
            str(salida_cli),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert resultado.returncode == 0
    assert salida_cli.read_text(encoding="utf-8") == contenido_repo


def test_conteos_coinciden_con_semilla():
    datos = json.loads(RUTA_SEMILLA_JSON.read_text(encoding="utf-8"))
    sql = RUTA_SEED_SQL.read_text(encoding="utf-8")

    inserts_procesos = re.findall(r"insert\s+into\s+public\.procesos\b", sql, re.IGNORECASE)
    inserts_llamadas = re.findall(r"insert\s+into\s+public\.llamadas\b", sql, re.IGNORECASE)
    inserts_tareas = re.findall(r"insert\s+into\s+public\.tareas\b", sql, re.IGNORECASE)
    inserts_cajas = re.findall(r"insert\s+into\s+public\.cajas\b", sql, re.IGNORECASE)
    inserts_estados = re.findall(r"insert\s+into\s+public\.tipos_estado\b", sql, re.IGNORECASE)
    inserts_historial = re.findall(r"insert\s+into\s+public\.historial\b", sql, re.IGNORECASE)

    assert len(inserts_procesos) == len(datos["procesos"])
    assert len(inserts_llamadas) == len(datos["llamadas"])
    assert len(inserts_tareas) == len(datos["tareas"])
    assert len(inserts_cajas) == len(datos["cajas"])
    assert len(inserts_estados) == len(datos["estados"])
    assert len(inserts_historial) == len(datos["historial"])


def test_escapado_comillas_simples():
    sql = generar_sql(
        {
            "cajas": [1],
            "estados": [],
            "procesos": [
                {
                    "hoja": "Procesos Institucionales",
                    "numero": 1,
                    "caja": 1,
                    "nombre": "O'Connor",
                    "tipo_proceso": "Prueba",
                    "radicado": "99999" + "0" * 18,
                    "estado_actual": "",
                    "anotaciones": "Nota con 'comillas'",
                    "id_poder": "",
                    "fecha_ultima": "2026-11-20T11:00:00-05:00",
                }
            ],
            "llamadas": [],
            "tareas": [],
            "historial": [],
        }
    )
    assert "'O''Connor'" in sql
    assert "'Nota con ''comillas'''" in sql


def test_seed_sql_sin_secretos_ni_urls_reales():
    sql = RUTA_SEED_SQL.read_text(encoding="utf-8")
    prefijo_jwt = "ey" + "J"

    assert "service_role" not in sql.lower()
    assert prefijo_jwt not in sql
    assert "supabase.co" not in sql.lower()
