"""Servicios que usa app.py. Los nombres se conservan de la versión que usaba hojas de cálculo."""

from .carga_inicial import obtener_datos_iniciales_batch_impl
from .catalogos import (
    crear_caja_impl,
    crear_estado_impl,
    obtener_cajas_impl,
    obtener_estados_impl,
)
from .comun import clear_cache
from .llamadas import (
    actualizar_registro_llamada_impl,
    eliminar_registro_llamada_impl,
    registrar_llamada_impl,
)
from .procesos import (
    actualizar_proceso,
    agregar_proceso,
    eliminar_proceso,
    mover_proceso,
    obtener_procesos,
)
from .sesion import cerrar_sesion_impl, estado_sesion_impl, iniciar_sesion_impl
from .tareas import (
    actualizar_estado_tarea_impl,
    agregar_tarea_impl,
    eliminar_tarea_impl,
    obtener_tareas_impl,
)

__all__ = [
    "actualizar_estado_tarea_impl",
    "actualizar_proceso",
    "actualizar_registro_llamada_impl",
    "agregar_proceso",
    "agregar_tarea_impl",
    "cerrar_sesion_impl",
    "clear_cache",
    "crear_caja_impl",
    "crear_estado_impl",
    "eliminar_proceso",
    "eliminar_registro_llamada_impl",
    "eliminar_tarea_impl",
    "estado_sesion_impl",
    "iniciar_sesion_impl",
    "mover_proceso",
    "obtener_cajas_impl",
    "obtener_datos_iniciales_batch_impl",
    "obtener_estados_impl",
    "obtener_procesos",
    "obtener_tareas_impl",
    "registrar_llamada_impl",
]
