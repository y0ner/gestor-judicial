// =========================================================================
//  MÓDULO DE INTERFAZ DE USUARIO (UI)
// =========================================================================
// Este archivo contiene funciones genéricas para manipular la interfaz de usuario,
// como modales, loaders, tooltips y otros componentes reutilizables.

// =========================================================================
//  GESTIÓN DEL LOADER
// =========================================================================

function showLoader() {
    const loader = document.getElementById('loading-overlay');
    if (!loader) {
        console.warn('No se encontró el elemento loading-overlay');
        return;
    }

    // Si ya está visible, no hacer nada
    if (!loader.classList.contains('hidden')) {
        return;
    }

    // Limpiar el flag de ocultarse si existía
    loader.dataset.isHiding = 'false';

    loader.innerHTML = `
        <div class="loading-dots-spinner">
            <div class="dot"></div>
            <div class="dot"></div>
            <div class="dot"></div>
        </div>
    `;
    loader.classList.remove('hidden');
    loader.style.display = 'flex';
    loader.style.opacity = '1';
    loader.style.pointerEvents = 'auto';
    loader.style.visibility = 'visible';

    // Force reflow para asegurar que la animación se active
    void loader.offsetHeight;
}

function hideLoader() {
    const loader = document.getElementById('loading-overlay');
    if (!loader) {
        console.warn('No se encontró el elemento loading-overlay');
        return;
    }

    // Si ya está hidden, no hacer nada
    if (loader.classList.contains('hidden')) {
        return;
    }

    // Marcar como ocultándose para evitar múltiples llamadas
    if (loader.dataset.isHiding === 'true') {
        return;
    }

    loader.dataset.isHiding = 'true';

    // Cambiar estilos para fade out
    loader.style.opacity = '0';
    loader.style.pointerEvents = 'none';
    loader.style.transition = 'opacity 0.3s ease';

    // Después del fade out, agregar clase hidden
    setTimeout(() => {
        loader.classList.add('hidden');
        loader.style.display = 'none';
        loader.style.visibility = 'hidden';

        // Limpiar en siguiente frame
        setTimeout(() => {
            loader.style.transition = '';
            loader.style.opacity = '';
            loader.style.visibility = '';
            loader.dataset.isHiding = 'false';
        }, 50);
    }, 300);
}

// =========================================================================
//  GESTIÓN DE MODALES (Principal y Alertas)
// =========================================================================

function cerrarModal() {
    const modal = document.getElementById('modal-container');
    if (modal) modal.classList.add('hidden');
    const content = document.getElementById('modal-content');
    if (content) content.innerHTML = '';
    const actions = document.getElementById('modal-actions');
    if (actions) actions.innerHTML = '';
}

/**
 * Muestra un modal de alerta personalizado.
 * @param {string} message - El mensaje a mostrar.
 * @param {string} title - El título del modal.
 */
function showCustomAlert(message, title = 'Información') {
    const modal = document.getElementById('alert-modal-container');
    const modalBox = document.getElementById('alert-modal-box');

    document.getElementById('alert-modal-title').textContent = title;
    document.getElementById('alert-modal-message').textContent = message;

    const actions = document.getElementById('alert-modal-actions');
    actions.innerHTML = '<button id="alert-ok-btn" class="btn btn-primary elastic-bounce">Aceptar</button>';

    modal.classList.remove('hidden');
    modalBox.style.animation = 'modal-enter 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) forwards';

    const okBtn = document.getElementById('alert-ok-btn');
    okBtn.focus();
    okBtn.onclick = () => {
        modalBox.style.animation = 'zoom-out 0.3s ease-in forwards';
        setTimeout(() => modal.classList.add('hidden'), 300);
    };
}

/**
 * Muestra un modal de confirmación personalizado y devuelve una promesa.
 * @param {string} message - La pregunta de confirmación.
 * @param {string} title - El título del modal.
 * @returns {Promise<boolean>} - Resuelve a true si se confirma, false si se cancela.
 */
function showCustomConfirm(message, title = 'Confirmar Acción') {
    return new Promise(resolve => {
        const modal = document.getElementById('alert-modal-container');
        document.getElementById('alert-modal-title').textContent = title;
        document.getElementById('alert-modal-message').textContent = message;

        const actions = document.getElementById('alert-modal-actions');
        actions.innerHTML = `
            <button id="confirm-cancel-btn" class="btn btn-secondary">Cancelar</button>
            <button id="confirm-ok-btn" class="btn btn-danger">Confirmar</button>
        `;

        modal.classList.remove('hidden');

        document.getElementById('confirm-ok-btn').onclick = () => { modal.classList.add('hidden'); resolve(true); };
        document.getElementById('confirm-cancel-btn').onclick = () => { modal.classList.add('hidden'); resolve(false); };
    });
}

/**
 * Calcula la posición del botón de filtro y posiciona el modal justo debajo.
 */
function positionFilterModal() {
    const button = document.getElementById('filtro-caja-btn');
    const modal = document.getElementById('filtro-caja-modal');
    if (!button || !modal) return;

    const rect = button.getBoundingClientRect();

    modal.style.left = `${rect.left}px`;
    modal.style.top = `${rect.bottom + 5}px`; // Con position:fixed, rect.bottom es la coordenada correcta.
}

// =========================================================================
//  CONFIGURACIÓN DE LISTENERS DE UI GLOBALES
// =========================================================================

function setupMainModalListeners() {
    const modalContainer = document.getElementById('modal-container');
    if (modalContainer) {
        modalContainer.addEventListener('click', (e) => { if (e.target === modalContainer) cerrarModal(); });
        window.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !modalContainer.classList.contains('hidden')) cerrarModal(); });

        const modalCloseButton = document.getElementById('modal-close-btn');
        if (modalCloseButton) {
            modalCloseButton.addEventListener('click', cerrarModal);
        }
    }
}

function setupHamburgerMenu() {
    const hamburgerMenu = document.getElementById('hamburger-menu');
    const nav = document.querySelector('header nav');
    if (hamburgerMenu && nav) {
        hamburgerMenu.addEventListener('click', () => {
            const isOpen = nav.classList.toggle('nav-open');
            hamburgerMenu.classList.toggle('open', isOpen);
            const icon = hamburgerMenu.querySelector('.material-icons');
            icon.textContent = isOpen ? 'close' : 'menu';
        });
    }
}

function setupScrollToTopButton() {
    const btnScrollTop = document.getElementById('btn-scroll-top');
    if (!btnScrollTop) return;

    // Contenedor principal que puede tener scroll (la tabla de procesos)
    const mainContainer = document.getElementById('main-container');
    const tablaContainer = document.querySelector('.tabla-responsive-container');

    // Función para verificar scroll y mostrar/ocultar botón
    const checkScroll = () => {
        // Verificar scroll de window O del contenedor de tabla
        const scrollY = window.scrollY || window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;
        const windowScroll = scrollY > 200;
        const containerScroll = tablaContainer && tablaContainer.scrollTop > 300;
        const mainScroll = mainContainer && mainContainer.scrollTop > 300;

        if (windowScroll || containerScroll || mainScroll) {
            btnScrollTop.classList.remove('hidden');
        } else {
            btnScrollTop.classList.add('hidden');
        }
    };

    // Escuchar scroll en múltiples elementos
    window.addEventListener('scroll', checkScroll, { passive: true });
    document.addEventListener('scroll', checkScroll, { passive: true });
    if (tablaContainer) tablaContainer.addEventListener('scroll', checkScroll);
    if (mainContainer) mainContainer.addEventListener('scroll', checkScroll, { passive: true });

    // Verificar estado inicial
    setTimeout(checkScroll, 100);

    // Al hacer clic, hacer scroll al inicio del elemento que tiene scroll
    btnScrollTop.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
        if (tablaContainer) tablaContainer.scrollTo({ top: 0, behavior: 'smooth' });
        if (mainContainer) mainContainer.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

function setupCustomTooltip() {
    const tooltip = document.getElementById('custom-tooltip');
    const tablaContainer = document.getElementById('contenedor-tabla-procesos');

    if (tooltip && tablaContainer) {
        tablaContainer.addEventListener('mouseover', (e) => {
            const cell = e.target.closest('td');
            if (!cell) return;

            if (cell.scrollWidth > cell.clientWidth) {
                tooltip.textContent = cell.textContent;
                tooltip.classList.remove('hidden');
            }
        });

        tablaContainer.addEventListener('mouseout', () => {
            tooltip.classList.add('hidden');
        });

        tablaContainer.addEventListener('mousemove', (e) => {
            if (!tooltip.classList.contains('hidden')) {
                let x = e.clientX + 15;
                let y = e.clientY + 15;

                if (x + tooltip.offsetWidth + 20 > window.innerWidth) {
                    x = e.clientX - tooltip.offsetWidth - 15;
                }

                tooltip.style.left = `${x}px`;
                tooltip.style.top = `${y}px`;
            }
        });
    }
}

function setupProcesoEspecialListener() {
    const checkbox = document.getElementById('modal-proceso-especial');
    const radicadoInput = document.getElementById('modal-radicado');

    if (!checkbox || !radicadoInput) return;

    const handleCheckboxChange = () => {
        if (checkbox.checked) {
            if (radicadoInput.value.trim() !== '') {
                showCustomConfirm(
                    "Esta acción eliminará el número de radicado actual. Esto es útil para procesos que no tienen un radicado numérico (ej: tutelas, recursos especiales).",
                    "¿Estás seguro?"
                ).then(confirmado => {
                    if (!confirmado) {
                        checkbox.checked = false;
                        return;
                    }
                    radicadoInput.disabled = true;
                    radicadoInput.value = '';
                });
            } else {
                radicadoInput.disabled = true;
            }
        } else {
            radicadoInput.disabled = false;
        }
    };

    checkbox.addEventListener('change', handleCheckboxChange);
}

// =========================================================================
//  GESTIÓN DE ANIMACIONES DE ELIMINACIÓN
// =========================================================================

/**
 * Elimina un elemento de la tabla con una animación de salida suave.
 * Previene congelamiento al eliminar rápidamente filas recién creadas.
 * @param {string} rowId - El ID de la fila (ej: "fila-123")
 * @param {number} duration - Duración de la animación en ms (default: 300)
 */
function removeRowWithAnimation(rowId, duration = 300) {
    const row = document.getElementById(rowId);
    if (!row) return;

    // Evitar múltiples eliminaciones simultáneas del mismo elemento
    if (row.dataset.isRemoving === 'true') return;
    row.dataset.isRemoving = 'true';

    // Aplicar animación de salida (fade out + slide up)
    row.style.animation = `fade-slide-out ${duration}ms cubic-bezier(0.34, 1.56, 0.64, 1) forwards`;
    row.style.pointerEvents = 'none';
    row.style.opacity = '0';

    // Eliminar del DOM después de que termine la animación
    setTimeout(() => {
        if (row && row.parentNode) {
            row.remove();
        }
    }, duration);
}

/**
 * Anima la salida de un elemento genérico (no solo filas de tabla).
 * @param {HTMLElement} element - El elemento a animar
 * @param {number} duration - Duración de la animación en ms
 */
function fadeOutElement(element, duration = 300) {
    if (!element) return Promise.resolve();

    return new Promise(resolve => {
        element.style.animation = `fade-slide-out ${duration}ms ease-out forwards`;
        element.style.pointerEvents = 'none';

        setTimeout(() => {
            if (element && element.parentNode) {
                element.remove();
            }
            resolve();
        }, duration);
    });
}