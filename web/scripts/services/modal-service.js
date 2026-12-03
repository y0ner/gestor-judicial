// =========================================================================
//  SERVICIO DE MODAL
// =========================================================================
// Gestión centralizada de modales

function cerrarModal() {
    const modal = document.getElementById('modal-container');
    if (modal) modal.classList.add('hidden');
    const content = document.getElementById('modal-content');
    if (content) content.innerHTML = '';
    const actions = document.getElementById('modal-actions');
    if (actions) actions.innerHTML = '';
}

function abrirModal(titulo, contenido, acciones = '') {
    const modal = document.getElementById('modal-container');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    if (!modal || !modalContent) {
        console.warn('Elementos del modal no encontrados');
        return;
    }

    modalContent.innerHTML = `<h3>${titulo}</h3>${contenido}`;
    modalActions.innerHTML = acciones;
    modal.classList.remove('hidden');
}

function mostrarModalAlerta(mensaje, titulo = 'Información') {
    const contenido = `<p>${mensaje}</p>`;
    const acciones = `<button onclick="cerrarModal()" class="btn btn-primary">Aceptar</button>`;
    abrirModal(titulo, contenido, acciones);
}

function mostrarModalConfirmacion(mensaje, onConfirm, titulo = '¿Confirmar?') {
    const contenido = `<p>${mensaje}</p>`;
    const acciones = `
        <button onclick="cerrarModal()" class="btn btn-secondary">Cancelar</button>
        <button onclick="confirmarAccion()" class="btn btn-primary">Confirmar</button>
    `;
    
    // Guardar la función de confirmación para que sea accesible
    window.confirmarAccion = function() {
        cerrarModal();
        onConfirm();
    };
    
    abrirModal(titulo, contenido, acciones);
}

// Backward compatibility - retorna una Promise
async function showCustomConfirm(mensaje, titulo = 'Confirmar Acción') {
    return new Promise((resolve) => {
        const contenido = `<p>${mensaje}</p>`;
        const acciones = `
            <button class="btn btn-secondary" onclick="window._confirmReject()">Cancelar</button>
            <button class="btn btn-primary" onclick="window._confirmResolve()">Confirmar</button>
        `;
        
        window._confirmResolve = function() {
            cerrarModal();
            resolve(true);
        };
        
        window._confirmReject = function() {
            cerrarModal();
            resolve(false);
        };
        
        abrirModal(titulo, contenido, acciones);
    });
}

// Backward compatibility - alias para mostrar alertas
async function showCustomAlert(mensaje, titulo = 'Información') {
    return new Promise((resolve) => {
        const contenido = `<p>${mensaje}</p>`;
        const acciones = `<button class="btn btn-primary" onclick="window._alertResolve()">Aceptar</button>`;
        
        window._alertResolve = function() {
            cerrarModal();
            resolve(true);
        };
        
        abrirModal(titulo, contenido, acciones);
    });
}

function setModalTitle(titulo) {
    const content = document.getElementById('modal-content');
    if (content) {
        const h3 = content.querySelector('h3');
        if (h3) h3.textContent = titulo;
    }
}

function clearModalFields() {
    const modal = document.getElementById('modal-container');
    const inputs = modal ? modal.querySelectorAll('input, textarea, select') : [];
    inputs.forEach(input => input.value = '');
}
