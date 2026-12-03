// =========================================================================
//  MÓDULO DE NAVEGACIÓN
// =========================================================================
// Este archivo maneja toda la lógica para cambiar entre vistas y pestañas.

/**
 * Configura todos los event listeners relacionados con la navegación.
 * Se llama una sola vez cuando el DOM está cargado.
 */
function setupNavigation() {
    const navLinks = document.querySelectorAll('header .nav-link');
    const btnRefresh = document.getElementById('btn-refresh');
    const navLinkProcesos = document.getElementById('nav-link-procesos');
    const tabLinks = document.querySelectorAll('.tabs-container .tab-link');

    // --- NAVEGACIÓN INTELIGENTE PARA "LISTADO DE PROCESOS" ---
    if (navLinkProcesos) {
        navLinkProcesos.addEventListener('click', (e) => {
            e.preventDefault();
            const syncStatus = document.getElementById('sync-status');

            // Si los datos no están sincronizados, muestra animación de carga y espera.
            if (!syncStatus.classList.contains('synced')) {
                navLinkProcesos.classList.add('nav-link-loading');
                // El callback 'initial_data_loaded_callback' en api.js se encargará de la navegación.
            } else {
                // Si ya está sincronizado, navega inmediatamente.
                navigateToVista('listado-procesos');
            }
        });
    }

    // --- NAVEGACIÓN PRINCIPAL ---
    navLinks.forEach(link => {
        // Excluimos los botones que no navegan directamente a una vista.
        if (link.id === 'btn-refresh' || link.id === 'nav-link-procesos') return;
        link.addEventListener('click', (e) => {
            e.preventDefault();
            navigateToVista(link.dataset.vista);
        });
    });

    // --- RECARGA FORZADA ---
    if (btnRefresh) {
        btnRefresh.addEventListener('click', (e) => {
            e.preventDefault();
            recargarVistaActiva(true); // Llama a la función global en script.js
        });
    }

    // --- NAVEGACIÓN POR PESTAÑAS (TABS) EN LA VISTA DE PROCESOS ---
    tabLinks.forEach(link => {
        link.addEventListener('click', () => {
            const sheetName = link.dataset.sheet;
            if (sheetName === activeSheetName) return; // No hacer nada si ya está activa

            activeSheetName = sheetName; // Actualiza el estado global
            
            // Resetear filtro de cajas cuando cambias de sheet
            filtroActivoCaja = null;
            const filtroLabel = document.getElementById('filtro-caja-label');
            if (filtroLabel) filtroLabel.textContent = 'Filtrar por Caja';
            
            tabLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            // Lógica dinámica para el botón de imprimir
            const existingPrintBtn = document.getElementById('btn-imprimir-llamadas');
            if (existingPrintBtn) existingPrintBtn.remove();

            if (sheetName === 'Llamadas') {
                const printBtn = document.createElement('button');
                printBtn.id = 'btn-imprimir-llamadas';
                printBtn.className = 'btn btn-secondary';
                printBtn.innerHTML = '<span class="material-icons">print</span>';
                printBtn.addEventListener('click', () => window.print());

                const btnAgregar = document.getElementById('btn-abrir-modal-agregar');
                if (btnAgregar) btnAgregar.parentNode.insertBefore(printBtn, btnAgregar);
            }

            // Limpiar búsqueda y cargar datos de la nueva pestaña
            const inputBusqueda = document.getElementById('input-busqueda');
            if (inputBusqueda) inputBusqueda.value = '';
            cargarListadoProcesos(false); // Llama a la función de la API
        });
    });
}

/**
 * Función centralizada para cambiar entre las diferentes vistas de la aplicación.
 * @param {string} targetVista - El ID de la vista a la que se quiere navegar.
 */
function navigateToVista(targetVista) {
    const navLinkProcesos = document.getElementById('nav-link-procesos');
    // No hacer nada si se intenta navegar a procesos mientras aún están cargando.
    if (navLinkProcesos && navLinkProcesos.classList.contains('nav-link-loading') && targetVista === 'listado-procesos') {
        return;
    }

    // Cierra el menú de hamburguesa si está abierto (en móvil)
    const hamburgerMenu = document.getElementById('hamburger-menu');
    const nav = document.querySelector('header nav');
    if (nav && nav.classList.contains('nav-open')) {
        nav.classList.remove('nav-open');
        if (hamburgerMenu) {
            hamburgerMenu.classList.remove('open');
            hamburgerMenu.querySelector('.material-icons').textContent = 'menu';
        }
    }

    // Actualiza el link activo en la barra de navegación
    document.querySelectorAll('header .nav-link').forEach(l => l.classList.remove('active'));
    const activeLink = document.querySelector(`.nav-link[data-vista="${targetVista}"]`);
    if (activeLink) activeLink.classList.add('active');

    vistaActiva = targetVista; // Actualiza el estado global

    // Oculta todas las vistas y muestra solo la activa
    document.querySelectorAll('.vista').forEach(vista => {
        vista.classList.remove('vista-activa');
        if (vista.id === `vista-${vistaActiva}`) {
            vista.classList.remove('hidden');
            vista.classList.add('vista-activa');
        } else {
            vista.classList.add('hidden');
        }
    });

    recargarVistaActiva(); // Llama a la función global para cargar el contenido de la vista
}