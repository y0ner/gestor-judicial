// =========================================================================
//  LÓGICA DE VISTA DE TAREAS
// =========================================================================
// Este archivo contiene toda la lógica para la vista "Tareas".

function manejarCambioEstadoTareaUI(event) {
    const checkbox = event.target;
    const textoTarea = checkbox.dataset.tareaTexto;
    const nuevoEstado = checkbox.checked ? 'Completada' : 'Pendiente';
    manejarCambioEstadoTarea(textoTarea, nuevoEstado); // Llama a la función de la API
}

async function solicitarEliminacionTareaUI(textoTarea) {
    const confirmado = await showCustomConfirm(
        `¿Estás seguro de que quieres eliminar la tarea "${textoTarea}"? Esta acción es permanente.`,
        "Confirmar Eliminación"
    );

    if (confirmado) {
        solicitarEliminacionTarea(textoTarea); // Llama a la función de la API
    }
}

function renderTareas(tareas) {
    const listaPendientes = document.getElementById('lista-tareas-pendientes');
    const listaCompletadas = document.getElementById('lista-tareas-completadas');
    if (!listaPendientes || !listaCompletadas) return;

    listaPendientes.innerHTML = '';
    listaCompletadas.innerHTML = '';

    if (!tareas || tareas.length === 0) {
        listaPendientes.innerHTML = '<li>No hay tareas pendientes.</li>';
        return;
    }

    let animationIndex = 0;
    tareas.forEach(tarea => {
        const li = document.createElement('li');
        li.classList.add('row-fade-in');
        li.style.animationDelay = `${animationIndex * 30}ms`;
        animationIndex++;

        if (tarea.Estado === 'Pendiente') {
            li.innerHTML = `<input type="checkbox" class="checkbox-tarea" data-tarea-texto="${tarea.Tarea}"> <span class="texto-tarea">${tarea.Tarea}</span>`;
            listaPendientes.appendChild(li);
        } else {
            li.innerHTML = `
                <input type="checkbox" class="checkbox-tarea" data-tarea-texto="${tarea.Tarea}" checked>
                <span class="texto-tarea">${tarea.Tarea}</span>
                <button class="btn-eliminar-tarea" title="Eliminar Tarea">
                    <span class="material-icons">delete_outline</span>
                </button>`;
            listaCompletadas.appendChild(li);
        }
    });

    document.querySelectorAll('.checkbox-tarea').forEach(checkbox => {
        checkbox.addEventListener('change', manejarCambioEstadoTareaUI);
    });
    document.querySelectorAll('.btn-eliminar-tarea').forEach(button => {
        const textoTarea = button.parentElement.querySelector('.texto-tarea').textContent;
        button.addEventListener('click', () => solicitarEliminacionTareaUI(textoTarea));
    });
}