// =========================================================================
//  LÓGICA DE VISTA DE CONFIGURACIÓN
// =========================================================================
// Este archivo contiene toda la lógica para la vista "Configuración".

function mostrarFeedbackGuardado(response) {
    const feedback = document.getElementById('save-feedback');
    if (response.success) {
        feedback.textContent = "¡Guardado con éxito!";
        feedback.style.color = "green";
        cargarArchivosPDF(); // Recargar PDFs en la vista principal
    } else {
        feedback.textContent = response.message || "Error al guardar.";
        feedback.style.color = "red";
    }
    setTimeout(() => { if (feedback) feedback.textContent = '' }, 3000);
}

function renderizarConfiguracion(config) {
    if (config) {
        document.getElementById('config-estados-folder').value = config.estados_folder || '';
    }
}
function manejarCreacionEstado() {
    const inputEstado = document.getElementById('input-nuevo-estado');
    const selectColor = document.getElementById('select-nuevo-estado-color');
    if (!inputEstado || !selectColor) return;
    
    const nuevoEstado = inputEstado.value.trim();
    const nuevoColor = selectColor.value;
    
    if (!nuevoEstado) {
        showCustomAlert("Por favor, ingrese un nombre para el nuevo estado.", "Error");
        return;
    }
    crearEstado(nuevoEstado, nuevoColor); // Llama a la función de la API
    inputEstado.value = ''; // Limpiar el input inmediatamente
}