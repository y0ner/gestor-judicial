"""Nombres de las "hojas" (pestañas) que ve la interfaz y su correspondencia con la base de datos.

La interfaz web sigue hablando de hojas, como cuando los datos vivían en una hoja de cálculo:
cada pestaña de la vista de procesos es una hoja y cada fila tiene columnas con nombre
("RADICADO", "CAJA"...). Aquí se define ese vocabulario en un solo lugar.
"""

HOJA_INSTITUCIONALES = "Procesos Institucionales"
HOJA_PARTICULARES = "Procesos Particulares"
HOJA_PODERES = "Poderes"
HOJA_ARCHIVADOS = "Archivados"
HOJA_LLAMADAS = "Llamadas"

# Hojas que guardan procesos (tabla `procesos`).
HOJAS_PROCESOS = [HOJA_INSTITUCIONALES, HOJA_PARTICULARES, HOJA_PODERES, HOJA_ARCHIVADOS]
# Todas las hojas que la interfaz carga al inicio, en el orden de sus pestañas.
HOJAS = HOJAS_PROCESOS + [HOJA_LLAMADAS]
# Hojas cuyos radicados se cruzan con los PDF de estados.
HOJAS_ACTIVAS = [HOJA_INSTITUCIONALES, HOJA_PARTICULARES]

# Categoría que se guarda en la columna `procesos.categoria` para cada hoja.
CATEGORIA_POR_HOJA = {
    HOJA_INSTITUCIONALES: "institucional",
    HOJA_PARTICULARES: "particular",
    HOJA_PODERES: "poder",
}
CATEGORIAS = list(CATEGORIA_POR_HOJA.values())

# Columnas que muestra la tabla, en orden. La interfaz construye el encabezado
# con las llaves del primer registro, así que el orden importa.
COLUMNAS_PROCESO = [
    "No.",
    "CAJA",
    "NOMBRE",
    "TIPO DE PROCESO",
    "RADICADO",
    "ESTADO ACTUAL",
    "ANOTACIONES",
    "FECHA ÚLT.",
]
COLUMNAS_PODER = ["ID PODER", "NOMBRE", "TIPO DE PROCESO", "FECHA ÚLT."]
COLUMNAS_LLAMADA = [
    "FECHA DE LLAMADA",
    "RADICADO",
    "NOMBRE",
    "TIPO DE PROCESO",
    "No.",
    "CAJA",
    "DETALLES DE LA LLAMADA",
]

# Columna de la interfaz -> campo de la base de datos.
CAMPO_POR_COLUMNA = {
    "No.": "numero",
    "CAJA": "caja",
    "NOMBRE": "nombre",
    "TIPO DE PROCESO": "tipo_proceso",
    "RADICADO": "radicado",
    "ESTADO ACTUAL": "estado_actual",
    "ANOTACIONES": "anotaciones",
    "ID PODER": "id_poder",
    "FECHA ÚLT.": "fecha_ultima",
    "FECHA DE LLAMADA": "fecha_llamada",
    "DETALLES DE LA LLAMADA": "detalles",
}

# Llave que identifica cada fila en la interfaz. Antes era el número de fila de la hoja
# de cálculo; ahora es el id de la base de datos (entero), con el mismo nombre para no
# cambiar la interfaz.
LLAVE_ID = "__row_index"

TAREA_PENDIENTE = "Pendiente"
TAREA_COMPLETADA = "Completada"
COLORES_ESTADO = ["verde", "amarillo", "rojo", "azul", "morado", "default"]


def es_hoja_de_procesos(hoja):
    return hoja in HOJAS_PROCESOS


def validar_hoja_de_procesos(hoja):
    if hoja not in HOJAS_PROCESOS:
        raise ValueError(f"Hoja desconocida: '{hoja}'.")
