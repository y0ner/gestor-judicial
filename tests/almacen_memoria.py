"""Almacén en memoria para probar los servicios sin base de datos.

También cumple las pruebas de contrato (tests/test_almacen_memoria.py), así que sirve de
implementación de referencia del contrato de backend/storage/base.py.
"""

import copy
import itertools
from datetime import datetime, timezone

from backend.storage.base import Almacen
from backend.storage.hojas import (
    CATEGORIA_POR_HOJA,
    HOJA_ARCHIVADOS,
    validar_hoja_de_procesos,
)

CAMPOS_TEXTO = ("nombre", "tipo_proceso", "radicado", "estado_actual", "anotaciones", "id_poder")
CAMPOS_LLAMADA_TEXTO = ("radicado", "nombre", "tipo_proceso", "detalles")


class AlmacenMemoria(Almacen):
    modo = "memoria"

    def __init__(self):
        self._ids = itertools.count(1)
        self.procesos = {}
        self.llamadas = {}
        self.tareas = []
        self.cajas = set()
        self.estados = []
        self.historial = []

    # --- procesos ---

    def _ubicacion(self, hoja, campos):
        if hoja == HOJA_ARCHIVADOS:
            return {"archivado": True}
        return {"archivado": False, "categoria": CATEGORIA_POR_HOJA[hoja]}

    def _pertenece(self, p, hoja):
        if hoja == HOJA_ARCHIVADOS:
            return p["archivado"]
        return not p["archivado"] and p["categoria"] == CATEGORIA_POR_HOJA[hoja]

    def listar_procesos(self, hoja):
        validar_hoja_de_procesos(hoja)
        return [copy.deepcopy(p) for p in self.procesos.values() if self._pertenece(p, hoja)]

    def obtener_proceso(self, proceso_id):
        p = self.procesos.get(proceso_id)
        return copy.deepcopy(p) if p else None

    def insertar_proceso(self, hoja, campos):
        validar_hoja_de_procesos(hoja)
        pid = next(self._ids)
        p = {"id": pid, "categoria": campos.get("categoria") or "institucional", "archivado": False,
             "numero": campos.get("numero"), "caja": campos.get("caja"),
             "fecha_ultima": campos.get("fecha_ultima")}
        for c in CAMPOS_TEXTO:
            p[c] = campos.get(c) or ""
        p.update(self._ubicacion(hoja, campos))
        self.procesos[pid] = p
        return pid

    def actualizar_proceso(self, proceso_id, hoja, campos):
        validar_hoja_de_procesos(hoja)
        p = self.procesos.get(proceso_id)
        if not p:
            return False
        for clave, valor in campos.items():
            if clave in ("id", "categoria", "archivado"):
                continue
            p[clave] = ("" if valor is None else valor) if clave in CAMPOS_TEXTO else valor
        p.update(self._ubicacion(hoja, campos))
        return True

    def eliminar_proceso(self, proceso_id):
        if self.procesos.pop(proceso_id, None) is None:
            return False
        for llamada in self.llamadas.values():
            if llamada["proceso_id"] == proceso_id:
                llamada["proceso_id"] = None
        return True

    # --- llamadas ---

    def listar_llamadas(self):
        return [copy.deepcopy(l) for l in self.llamadas.values()]

    def insertar_llamada(self, campos):
        lid = next(self._ids)
        l = {"id": lid, "proceso_id": campos.get("proceso_id"), "fecha_llamada": campos.get("fecha_llamada"),
             "numero": campos.get("numero"), "caja": campos.get("caja")}
        for c in CAMPOS_LLAMADA_TEXTO:
            l[c] = campos.get(c) or ""
        self.llamadas[lid] = l
        return lid

    def actualizar_llamada(self, llamada_id, campos):
        l = self.llamadas.get(llamada_id)
        if not l:
            return False
        l.update({k: v for k, v in campos.items() if k != "id"})
        return True

    def eliminar_llamada(self, llamada_id):
        return self.llamadas.pop(llamada_id, None) is not None

    # --- tareas ---

    def listar_tareas(self):
        return copy.deepcopy(self.tareas)

    def insertar_tarea(self, texto, estado="Pendiente"):
        tid = next(self._ids)
        self.tareas.append({"id": tid, "texto": texto, "estado": estado})
        return tid

    def _tarea(self, texto):
        return next((t for t in self.tareas if t["texto"] == texto), None)

    def actualizar_estado_tarea(self, texto, estado):
        t = self._tarea(texto)
        if not t:
            return False
        t["estado"] = estado
        return True

    def eliminar_tarea(self, texto):
        t = self._tarea(texto)
        if not t:
            return False
        self.tareas.remove(t)
        return True

    # --- catálogos ---

    def listar_cajas(self):
        return sorted(self.cajas)

    def insertar_caja(self, numero):
        if numero in self.cajas:
            raise ValueError(f"La caja '{numero}' ya existe.")
        self.cajas.add(numero)

    def listar_estados(self):
        return copy.deepcopy(self.estados)

    def insertar_estado(self, estado, color):
        if any(e["estado"].lower() == estado.strip().lower() for e in self.estados):
            raise ValueError(f"El estado '{estado}' ya existe.")
        self.estados.append({"estado": estado.strip(), "color": color})

    # --- historial ---

    def guardar_coincidencia(self, radicado, juzgado, archivo_origen):
        if any(h["radicado"] == radicado and h["archivo_origen"] == archivo_origen for h in self.historial):
            return
        self.historial.append({"id": next(self._ids), "radicado": radicado, "juzgado": juzgado,
                               "archivo_origen": archivo_origen, "fecha": datetime.now(timezone.utc)})

    def listar_historial(self, limite=50):
        orden = sorted(self.historial, key=lambda h: (h["fecha"], h["id"]), reverse=True)
        return [{k: v for k, v in h.items() if k != "id"} for h in orden[:limite]]
