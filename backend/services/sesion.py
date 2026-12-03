"""Inicio de sesión. Solo hace falta en el modo Supabase; en el modo local siempre hay sesión."""

from backend.storage import CredencialesInvalidas

from .comun import almacen, clear_cache, manejar_errores


@manejar_errores
def estado_sesion_impl():
    a = almacen()
    return {
        "success": True,
        "data": {
            "modo": a.modo,
            "requiere_sesion": a.requiere_sesion,
            "sesion_activa": a.sesion_activa(),
            "usuario": a.usuario_actual(),
        },
    }


@manejar_errores
def iniciar_sesion_impl(email, password):
    email = (email or "").strip()
    if not email or not password:
        raise ValueError("Escribe tu correo y tu contraseña.")
    try:
        almacen().iniciar_sesion(email, password)
    except CredencialesInvalidas as e:
        mensaje = str(e) or "Correo o contraseña incorrectos."
        return {"success": False, "error": "credenciales", "message": mensaje}
    clear_cache()
    return {"success": True, "message": "Sesión iniciada."}


@manejar_errores
def cerrar_sesion_impl():
    almacen().cerrar_sesion()
    clear_cache()
    return {"success": True, "message": "Sesión cerrada."}
