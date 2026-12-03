"""Elección del almacenamiento según las variables de entorno (sin red)."""

import pytest

from backend.storage import crear_almacen
from backend.storage.hojas import HOJA_INSTITUCIONALES


@pytest.fixture
def entorno_limpio(monkeypatch, tmp_path):
    """Carpeta de datos vacía (sin .env) y sin variables de Supabase ni de demo."""
    for var in ("SUPABASE_URL", "SUPABASE_ANON_KEY", "GESTOR_DEMO"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("GESTOR_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("GESTOR_DB_PATH", str(tmp_path / "gestor.db"))
    return tmp_path


def test_sin_env_usa_sqlite_con_datos_de_demostracion(entorno_limpio):
    almacen = crear_almacen()
    assert almacen.modo == "local"
    assert almacen.requiere_sesion is False
    assert len(almacen.listar_procesos(HOJA_INSTITUCIONALES)) > 0


def test_gestor_demo_0_crea_la_base_vacia(entorno_limpio, monkeypatch):
    monkeypatch.setenv("GESTOR_DEMO", "0")
    almacen = crear_almacen()
    assert almacen.modo == "local"
    assert almacen.listar_procesos(HOJA_INSTITUCIONALES) == []
    assert almacen.listar_tareas() == []


def test_gestor_demo_en_el_archivo_env(entorno_limpio, monkeypatch):
    (entorno_limpio / ".env").write_text("GESTOR_DEMO=0\n", encoding="utf-8")
    almacen = crear_almacen()
    assert almacen.listar_procesos(HOJA_INSTITUCIONALES) == []


def test_supabase_url_sin_clave_falla_con_mensaje_claro(entorno_limpio, monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://ejemplo.invalid")
    with pytest.raises(RuntimeError, match="SUPABASE_ANON_KEY"):
        crear_almacen()


def test_supabase_url_y_clave_usan_el_adaptador_sin_red(entorno_limpio, monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://ejemplo.invalid")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "clave-publica-de-prueba")
    almacen = crear_almacen()
    assert almacen.modo == "supabase"
    assert almacen.requiere_sesion is True
    assert almacen.sesion_activa() is False
