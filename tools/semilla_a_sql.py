"""Genera ``supabase/seed.sql`` a partir de ``backend/storage/semilla_demo.json``."""

import argparse
import json
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from backend.storage.hojas import (  # noqa: E402
    CATEGORIA_POR_HOJA,
    HOJA_ARCHIVADOS,
    validar_hoja_de_procesos,
)

RUTA_SEMILLA_DEFECTO = RAIZ / "backend" / "storage" / "semilla_demo.json"
RUTA_SALIDA_DEFECTO = RAIZ / "supabase" / "seed.sql"


def literal_texto(valor):
    """Convierte un texto a literal SQL escapando comillas simples."""
    texto = "" if valor is None else str(valor)
    return "'" + texto.replace("'", "''") + "'"


def literal_entero(valor):
    """Convierte un entero opcional a literal SQL."""
    return "null" if valor is None else str(int(valor))


def literal_booleano(valor):
    """Convierte un booleano a literal SQL."""
    return "true" if valor else "false"


def literal_fecha(valor):
    """Conserva la fecha ISO 8601 con su offset como literal SQL o null."""
    if not valor:
        return "null"
    return literal_texto(valor)


def _categoria_y_archivado(proceso):
    hoja = proceso["hoja"]
    validar_hoja_de_procesos(hoja)
    if hoja == HOJA_ARCHIVADOS:
        return (proceso.get("categoria") or "institucional"), True
    return CATEGORIA_POR_HOJA[hoja], False


def generar_sql(datos):
    """Genera el contenido SQL determinista para poblar la base desde la semilla."""
    lineas = [
        "-- Semilla de demostración generada desde backend/storage/semilla_demo.json.",
        "-- No editar manualmente; regenerar con: python tools/semilla_a_sql.py",
        "",
        "begin;",
        "",
        "-- Cajas",
    ]

    for numero in datos.get("cajas", []):
        lineas.append(
            f"insert into public.cajas (numero) values ({int(numero)}) "
            "on conflict (numero) do nothing;"
        )

    lineas.extend(["", "-- Tipos de estado"])
    for item in datos.get("estados", []):
        estado = literal_texto(item["estado"])
        color = literal_texto(item.get("color") or "default")
        lineas.append(
            f"insert into public.tipos_estado (estado, color) values ({estado}, {color}) "
            "on conflict (lower(estado)) do nothing;"
        )

    lineas.extend(["", "-- Procesos"])
    for p in datos.get("procesos", []):
        categoria, archivado = _categoria_y_archivado(p)
        valores = [
            literal_texto(categoria),
            literal_booleano(archivado),
            literal_entero(p.get("numero")),
            literal_entero(p.get("caja")),
            literal_texto(p.get("nombre", "")),
            literal_texto(p.get("tipo_proceso", "")),
            literal_texto(p.get("radicado", "")),
            literal_texto(p.get("estado_actual", "")),
            literal_texto(p.get("anotaciones", "")),
            literal_texto(p.get("id_poder", "")),
            literal_fecha(p.get("fecha_ultima")),
        ]
        lineas.append(
            "insert into public.procesos "
            "(categoria, archivado, numero, caja, nombre, tipo_proceso, "
            "radicado, estado_actual, anotaciones, id_poder, fecha_ultima) "
            f"values ({', '.join(valores)});"
        )

    lineas.extend(["", "-- Llamadas"])
    for llamada in datos.get("llamadas", []):
        rad_proceso = (llamada.get("proceso_radicado") or "").strip()
        if rad_proceso:
            proceso_id_sql = (
                "(select id from public.procesos "
                f"where radicado = {literal_texto(rad_proceso)} order by id limit 1)"
            )
        else:
            proceso_id_sql = "null"
        valores = [
            proceso_id_sql,
            literal_fecha(llamada.get("fecha_llamada")),
            literal_texto(llamada.get("radicado", "")),
            literal_texto(llamada.get("nombre", "")),
            literal_texto(llamada.get("tipo_proceso", "")),
            literal_entero(llamada.get("numero")),
            literal_entero(llamada.get("caja")),
            literal_texto(llamada.get("detalles", "")),
        ]
        lineas.append(
            "insert into public.llamadas "
            "(proceso_id, fecha_llamada, radicado, nombre, tipo_proceso, numero, caja, detalles) "
            f"values ({', '.join(valores)});"
        )

    lineas.extend(["", "-- Tareas"])
    for tarea in datos.get("tareas", []):
        texto = literal_texto(tarea["texto"])
        estado = literal_texto(tarea.get("estado") or "Pendiente")
        lineas.append(
            f"insert into public.tareas (texto, estado) values ({texto}, {estado});"
        )

    lineas.extend(["", "-- Historial"])
    for item in datos.get("historial", []):
        valores = [
            literal_texto(item["radicado"]),
            literal_texto(item["juzgado"]),
            literal_texto(item["archivo_origen"]),
            literal_fecha(item.get("fecha")),
        ]
        lineas.append(
            "insert into public.historial (radicado, juzgado, archivo_origen, fecha) "
            f"values ({', '.join(valores)}) on conflict (radicado, archivo_origen) do nothing;"
        )

    lineas.extend(["", "commit;", ""])
    return "\n".join(lineas)


def generar_sql_desde_archivo(ruta_json=RUTA_SEMILLA_DEFECTO):
    """Lee un archivo JSON de semilla y devuelve el SQL generado."""
    with Path(ruta_json).open("r", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    return generar_sql(datos)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Genera supabase/seed.sql desde backend/storage/semilla_demo.json."
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=RUTA_SEMILLA_DEFECTO,
        help="Ruta al archivo JSON de semilla.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=RUTA_SALIDA_DEFECTO,
        help="Ruta del archivo SQL de salida.",
    )
    args = parser.parse_args(argv)

    sql = generar_sql_desde_archivo(args.entrada)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(sql, encoding="utf-8")
    print(f"Semilla SQL generada en: {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
