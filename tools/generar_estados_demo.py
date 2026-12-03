"""Genera los PDF ficticios de estados de demostración desde semilla_demo.json."""

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import unicodedata

from fpdf import FPDF
from fpdf.fonts import FontFace

RAIZ_REPO = Path(__file__).resolve().parent.parent
RUTA_SEMILLA_POR_DEFECTO = RAIZ_REPO / "backend" / "storage" / "semilla_demo.json"
CARPETA_SALIDA_POR_DEFECTO = RAIZ_REPO / "demo" / "estados"

RUTA_DEJAVU_SANS = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RUTA_DEJAVU_SANS_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
RUTA_DEJAVU_MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
RUTA_DEJAVU_MONO_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")

FRANJA_DEMO = "DOCUMENTO FICTICIO DE DEMOSTRACIÓN - Gestor Judicial"

MESES_ES = {
    1: "enero",
    2: "febrero",
    3: "marzo",
    4: "abril",
    5: "mayo",
    6: "junio",
    7: "julio",
    8: "agosto",
    9: "septiembre",
    10: "octubre",
    11: "noviembre",
    12: "diciembre",
}


def transliterar_ascii(texto):
    """Convierte caracteres acentuados y ñ a ASCII para fuentes base de fpdf2."""
    normalizado = unicodedata.normalize("NFKD", str(texto))
    return normalizado.encode("ascii", "ignore").decode("ascii")


def formatear_fecha_es(fecha_iso):
    """Convierte una fecha YYYY-MM-DD al formato largo en español."""
    fecha = date.fromisoformat(fecha_iso)
    return f"{fecha.day} de {MESES_ES[fecha.month]} de {fecha.year}"


def extraer_titulo_estado(nombre_archivo):
    """Extrae 'ESTADO No. NNN' del nombre del archivo PDF."""
    coincidencia = re.search(r"ESTADO\s+No\.\s*(\d+)", nombre_archivo, re.IGNORECASE)
    if coincidencia:
        return f"ESTADO No. {coincidencia.group(1)}"
    return "ESTADO"


class DocumentoEstadoPDF(FPDF):
    """Documento carta horizontal para un estado judicial de demostración."""

    def __init__(self):
        super().__init__(orientation="L", unit="mm", format="letter")
        self.fuente_texto = "Helvetica"
        self.fuente_mono = "Courier"
        self.usa_ttf = False

    def preparar_texto(self, texto):
        if self.usa_ttf:
            return str(texto)
        return transliterar_ascii(texto)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(203, 213, 225)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.set_y(-11)
        self.set_font(self.fuente_texto, size=8)
        self.set_text_color(100, 116, 139)
        pie_izq = self.preparar_texto("Gestor Judicial · Datos ficticios de demostración")
        pie_der = self.preparar_texto(f"Página {self.page_no()} de {{nb}}")
        ancho_util = self.w - self.l_margin - self.r_margin
        self.cell(ancho_util / 2, 6, pie_izq, align="L")
        self.cell(ancho_util / 2, 6, pie_der, align="R")


def _configurar_fuentes(pdf):
    """Registra DejaVu TTF del sistema si existen; si no, usa Helvetica y Courier."""
    if RUTA_DEJAVU_SANS.is_file() and RUTA_DEJAVU_MONO.is_file():
        pdf.add_font("DejaVuSans", "", str(RUTA_DEJAVU_SANS))
        if RUTA_DEJAVU_SANS_BOLD.is_file():
            pdf.add_font("DejaVuSans", "B", str(RUTA_DEJAVU_SANS_BOLD))
        else:
            pdf.add_font("DejaVuSans", "B", str(RUTA_DEJAVU_SANS))

        pdf.add_font("DejaVuSansMono", "", str(RUTA_DEJAVU_MONO))
        if RUTA_DEJAVU_MONO_BOLD.is_file():
            pdf.add_font("DejaVuSansMono", "B", str(RUTA_DEJAVU_MONO_BOLD))
        else:
            pdf.add_font("DejaVuSansMono", "B", str(RUTA_DEJAVU_MONO))
        pdf.fuente_texto = "DejaVuSans"
        pdf.fuente_mono = "DejaVuSansMono"
        pdf.usa_ttf = True
        return

    pdf.fuente_texto = "Helvetica"
    pdf.fuente_mono = "Courier"
    pdf.usa_ttf = False


def generar_pdf_estado(estado, ruta_destino):
    """Genera un PDF determinista para una entrada de estados_demo."""
    ruta_destino = Path(ruta_destino)
    ruta_destino.parent.mkdir(parents=True, exist_ok=True)

    pdf = DocumentoEstadoPDF()
    _configurar_fuentes(pdf)
    fuente_texto = pdf.fuente_texto
    fuente_mono = pdf.fuente_mono

    fecha_doc = date.fromisoformat(estado["fecha"])
    fecha_creacion = datetime(
        fecha_doc.year, fecha_doc.month, fecha_doc.day, 8, 0, 0, tzinfo=timezone.utc
    )
    pdf.set_creation_date(fecha_creacion)
    pdf.set_title(pdf.preparar_texto(f"{estado['despacho']} - {extraer_titulo_estado(estado['archivo'])}"))
    pdf.set_author("Gestor Judicial")
    pdf.set_creator("tools/generar_estados_demo.py")

    pdf.set_margins(12.7, 12.0, 12.7)
    pdf.set_auto_page_break(auto=True, margin=16.0)
    pdf.alias_nb_pages()
    pdf.add_page()

    ancho_util = pdf.w - pdf.l_margin - pdf.r_margin  # 254.0 mm en carta horizontal

    # Encabezado institucional ficticio (sin escudos ni entidades oficiales).
    y_inicio_encabezado = pdf.get_y()
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_line_width(0.35)
    pdf.rect(pdf.l_margin, y_inicio_encabezado, ancho_util, 22, style="FD")

    pdf.set_xy(pdf.l_margin, y_inicio_encabezado + 2.5)
    pdf.set_font(fuente_texto, style="B", size=13)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(ancho_util, 6.5, pdf.preparar_texto(estado["despacho"]), align="C", new_x="LMARGIN", new_y="NEXT")

    titulo_estado = extraer_titulo_estado(estado["archivo"])
    fecha_larga = formatear_fecha_es(estado["fecha"])
    pdf.set_font(fuente_texto, style="B", size=10.5)
    pdf.set_text_color(51, 65, 85)
    pdf.cell(
        ancho_util,
        5.5,
        pdf.preparar_texto(f"{titulo_estado}  |  {fecha_larga}"),
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_font(fuente_texto, size=8.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(
        ancho_util,
        4.5,
        pdf.preparar_texto(f"Despacho de demostración · {estado['juzgado']}"),
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Franja visible que identifica el documento como ficticio.
    pdf.set_y(y_inicio_encabezado + 25.5)
    pdf.set_fill_color(254, 243, 199)
    pdf.set_draw_color(217, 119, 6)
    pdf.set_line_width(0.4)
    pdf.set_font(fuente_texto, style="B", size=9.5)
    pdf.set_text_color(146, 64, 14)
    pdf.cell(
        ancho_util,
        8.0,
        pdf.preparar_texto(FRANJA_DEMO),
        border=1,
        align="C",
        fill=True,
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4.0)

    # Tabla principal de procesos notificados.
    pdf.set_font(fuente_texto, size=8.5)
    pdf.set_text_color(15, 23, 42)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_line_width(0.25)

    estilo_encabezado = FontFace(
        family=fuente_texto,
        emphasis="BOLD",
        size_pt=8.5,
        color=(255, 255, 255),
        fill_color=(30, 41, 59),
    )
    estilo_radicado = FontFace(
        family=fuente_mono,
        size_pt=8.0,
        color=(15, 23, 42),
    )

    anchos = (12, 48, 46, 48, 48, 52)  # Suma: 254 mm
    alineaciones = ("CENTER", "CENTER", "LEFT", "LEFT", "LEFT", "LEFT")
    encabezados = ["No.", "Radicado", "Clase de proceso", "Demandante", "Demandado", "Actuación"]

    with pdf.table(
        width=ancho_util,
        col_widths=anchos,
        text_align=alineaciones,
        v_align="MIDDLE",
        borders_layout="ALL",
        cell_fill_mode="ROWS",
        cell_fill_color=(248, 250, 252),
        headings_style=estilo_encabezado,
        line_height=4.8,
        padding=(2.0, 2.2),
        min_row_height=9.0,
        repeat_headings=1,
    ) as tabla:
        fila_encabezado = tabla.row()
        for titulo_col in encabezados:
            fila_encabezado.cell(pdf.preparar_texto(titulo_col))

        for indice, fila in enumerate(estado["filas"], start=1):
            fila_tabla = tabla.row()
            fila_tabla.cell(str(indice))
            fila_tabla.cell(str(fila["radicado"]), style=estilo_radicado)
            fila_tabla.cell(pdf.preparar_texto(fila["clase"]))
            fila_tabla.cell(pdf.preparar_texto(fila["demandante"]))
            fila_tabla.cell(pdf.preparar_texto(fila["demandado"]))
            fila_tabla.cell(pdf.preparar_texto(fila["actuacion"]))

    pdf.output(str(ruta_destino))
    return ruta_destino


def generar_todos(salida=None, ruta_semilla=None):
    """Genera todos los PDF definidos en estados_demo de semilla_demo.json."""
    carpeta_salida = Path(salida) if salida else CARPETA_SALIDA_POR_DEFECTO
    archivo_semilla = Path(ruta_semilla) if ruta_semilla else RUTA_SEMILLA_POR_DEFECTO

    with open(archivo_semilla, "r", encoding="utf-8") as f:
        datos = json.load(f)

    generados = []
    for estado in datos.get("estados_demo", []):
        destino = carpeta_salida / estado["juzgado"] / estado["archivo"]
        generar_pdf_estado(estado, destino)
        generados.append(destino)
    return generados


def main(argv=None):
    """Punto de entrada CLI para generar los PDF de estados de demostración."""
    parser = argparse.ArgumentParser(
        description="Genera los PDF ficticios de estados de demostración."
    )
    parser.add_argument(
        "--salida",
        help="Carpeta de salida (por defecto demo/estados del repositorio).",
    )
    args = parser.parse_args(argv)
    generados = generar_todos(salida=args.salida)
    print(f"Generados {len(generados)} archivos PDF en {args.salida or CARPETA_SALIDA_POR_DEFECTO}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
