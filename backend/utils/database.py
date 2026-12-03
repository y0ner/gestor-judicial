"""Historial de coincidencias. Se guarda en la misma capa de almacenamiento que los procesos."""

from backend.storage import get_almacen


def inicializar_db():
    """Prepara el almacenamiento al abrir la app (en modo local crea gestor.db con la semilla)."""
    almacen = get_almacen()
    print(f"Almacenamiento listo: modo {almacen.modo}.")
    return almacen


def guardar_coincidencia_db(radicado, juzgado, archivo_origen):
    """Guarda una coincidencia, ignorando duplicados (mismo radicado y archivo)."""
    get_almacen().guardar_coincidencia(radicado, juzgado, archivo_origen)


def obtener_historial_db(limite=50):
    """Últimas coincidencias, de la más reciente a la más antigua, con la fecha en ISO 8601."""
    try:
        historial = get_almacen().listar_historial(limite)
    except Exception as e:  # La vista de historial espera una lista; el error queda en consola.
        print(f"ERROR al leer el historial: {e!r}")
        return []
    return [
        {
            "radicado": h["radicado"],
            "juzgado": h["juzgado"],
            "archivo_origen": h["archivo_origen"],
            "fecha": h["fecha"].isoformat() if h.get("fecha") else "",
        }
        for h in historial
    ]
