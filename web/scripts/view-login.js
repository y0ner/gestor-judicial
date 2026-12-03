// =========================================================================
//  INICIO DE SESIÓN Y ESTADO DE ALMACENAMIENTO (Modo Supabase)
// =========================================================================

/**
 * Consulta al backend si se requiere iniciar sesión y si ya hay una activa.
 * Actualiza la tarjeta de Almacenamiento en Configuración.
 * @returns {Promise<boolean>} true si la app puede cargar datos (modo local o sesión activa).
 */
async function verificarSesion() {
    try {
        const respuesta = await eel.estado_sesion()();
        if (!respuesta || !respuesta.success || !respuesta.data) {
            return false;
        }
        const estado = respuesta.data;
        renderizarAlmacenamiento(estado);
        return !estado.requiere_sesion || Boolean(estado.sesion_activa);
    } catch (error) {
        console.error('Error al verificar estado de sesión:', error);
        return false;
    }
}

/**
 * Muestra la pantalla de inicio de sesión encima de toda la aplicación.
 */
function mostrarLogin() {
    if (typeof hideLoader === 'function') hideLoader();
    if (typeof cerrarModal === 'function') cerrarModal();

    const vistaLogin = document.getElementById('vista-login');
    const errorEl = document.getElementById('login-error');
    const emailInput = document.getElementById('login-email');
    const passwordInput = document.getElementById('login-password');

    if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.add('hidden');
    }
    if (passwordInput) passwordInput.value = '';
    if (vistaLogin) vistaLogin.classList.remove('hidden');

    if (emailInput && !emailInput.value.trim()) {
        emailInput.focus();
    } else if (passwordInput) {
        passwordInput.focus();
    }
}

/**
 * Oculta la pantalla de inicio de sesión y limpia errores o credenciales temporales.
 */
function ocultarLogin() {
    const vistaLogin = document.getElementById('vista-login');
    const errorEl = document.getElementById('login-error');
    const passwordInput = document.getElementById('login-password');

    if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.add('hidden');
    }
    if (passwordInput) passwordInput.value = '';
    if (vistaLogin) vistaLogin.classList.add('hidden');
}

/**
 * Actualiza la tarjeta de Almacenamiento en Configuración.
 * @param {Object} estado - Datos devueltos por eel.estado_sesion().
 */
function renderizarAlmacenamiento(estado) {
    const textoEl = document.getElementById('almacenamiento-estado');
    const btnCerrar = document.getElementById('btn-cerrar-sesion');
    if (!textoEl || !btnCerrar) return;

    const esSupabase = Boolean(estado && (estado.modo === 'supabase' || estado.requiere_sesion));
    if (esSupabase) {
        textoEl.textContent = estado.usuario
            ? `Supabase · ${estado.usuario}`
            : 'Supabase';
        btnCerrar.classList.toggle('hidden', !estado.sesion_activa);
    } else {
        textoEl.textContent = 'Local (SQLite, datos de demostración)';
        btnCerrar.classList.add('hidden');
    }
}

function _limpiarCacheLocalApp() {
    if (typeof clearCache === 'function') {
        clearCache();
    }
    if (typeof ALL_SHEET_NAMES !== 'undefined') {
        ALL_SHEET_NAMES.forEach(sheet => {
            localStorage.removeItem(`cache_procesos_${sheet}`);
        });
    }
    localStorage.removeItem('cache_tareas');

    if (typeof todosLosProcesos !== 'undefined') todosLosProcesos = [];
    if (typeof todasLasTareas !== 'undefined') todasLasTareas = [];
    if (typeof todosLosEstados !== 'undefined') todosLosEstados = [];
    if (typeof todasLasCajas !== 'undefined') todasLasCajas = [];

    const syncStatus = document.getElementById('sync-status');
    if (syncStatus) {
        syncStatus.classList.remove('synced');
        syncStatus.title = 'Sincronizando datos en segundo plano...';
    }
}

/**
 * Cierra la sesión en Supabase, limpia la caché local y vuelve al login.
 */
async function cerrarSesionUI() {
    const btnCerrar = document.getElementById('btn-cerrar-sesion');
    if (btnCerrar) btnCerrar.disabled = true;
    try {
        await eel.cerrar_sesion()();
    } catch (error) {
        console.error('Error al cerrar sesión:', error);
    } finally {
        if (btnCerrar) btnCerrar.disabled = false;
        _limpiarCacheLocalApp();
        if (typeof navigateToVista === 'function') navigateToVista('principal');
        renderizarAlmacenamiento({
            modo: 'supabase',
            requiere_sesion: true,
            sesion_activa: false,
            usuario: null,
        });
        mostrarLogin();
    }
}

function _mostrarErrorLogin(mensaje) {
    const errorEl = document.getElementById('login-error');
    if (!errorEl) return;
    errorEl.textContent = mensaje || 'No se pudo iniciar sesión.';
    errorEl.classList.remove('hidden');
}

async function _manejarSubmitLogin(event) {
    event.preventDefault();
    const emailInput = document.getElementById('login-email');
    const passwordInput = document.getElementById('login-password');
    const btnLogin = document.getElementById('btn-login');
    const errorEl = document.getElementById('login-error');

    if (!emailInput || !passwordInput || !btnLogin || btnLogin.disabled) return;

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.add('hidden');
    }

    btnLogin.disabled = true;
    try {
        const respuesta = await eel.iniciar_sesion(email, password)();
        if (respuesta && respuesta.success) {
            ocultarLogin();
            await iniciarApp();
        } else {
            _mostrarErrorLogin((respuesta && respuesta.message) || 'Correo o contraseña incorrectos.');
            passwordInput.focus();
        }
    } catch (error) {
        console.error('Error al iniciar sesión:', error);
        _mostrarErrorLogin('No se pudo conectar con el servicio de autenticación.');
    } finally {
        btnLogin.disabled = false;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const formLogin = document.getElementById('form-login');
    if (formLogin) {
        formLogin.addEventListener('submit', _manejarSubmitLogin);
    }

    const btnCerrar = document.getElementById('btn-cerrar-sesion');
    if (btnCerrar) {
        btnCerrar.addEventListener('click', cerrarSesionUI);
    }
});
