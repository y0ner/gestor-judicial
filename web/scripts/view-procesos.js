// =========================================================================
//  LÓGICA DE VISTA DE PROCESOS
// =========================================================================
// Este archivo contiene toda la lógica para la vista "Listado de Procesos",
// incluyendo renderizado de tabla, modales, filtros y eventos.

// ===== VARIABLES GLOBALES =====
let filtroActivoCaja = null; // Almacena el filtro de caja activo

/**
 * Refresca la tabla de procesos forzando una recarga desde el backend,
 * pero mantiene el filtro de búsqueda actual del usuario.
 */
async function refrescarYFiltrarProcesos() {
    // Evitar múltiples refrescos simultáneos
    if (refrescarYFiltrarProcesos.inProgress) {
        return;
    }
    refrescarYFiltrarProcesos.inProgress = true;

    try {
        // Cargar datos SIN mostrar loader (ya debería haber sido mostrado)
        const cacheKey = `cache_procesos_${activeSheetName}`;
        const contenedor = document.getElementById('contenedor-tabla-procesos');
        
        await cargarYCachearEstados(true);
        const respuesta = await getProcesos(activeSheetName, true);
        
        if (manejarRespuesta(respuesta, contenedor)) {
            const nuevosProcesos = respuesta.data;
            if (!deepEqual(nuevosProcesos, todosLosProcesos)) {
                todosLosProcesos = nuevosProcesos;
                saveToLocalStorage(cacheKey, nuevosProcesos);
            }
        }

        // Si hay un filtro de caja activo, aplicarlo; si no, mostrar todo
        if (filtroActivoCaja) {
            filtrarPorCaja(filtroActivoCaja);
        } else {
            // Re-aplica el filtro de búsqueda después de recargar
            const inputBusqueda = document.getElementById('input-busqueda');
            const termino = inputBusqueda ? inputBusqueda.value.toLowerCase().trim() : '';
            const procesosFiltrados = todosLosProcesos.filter(p => Object.values(p).join(' ').toLowerCase().includes(termino));
            renderTable(procesosFiltrados);
        }
    } finally {
        refrescarYFiltrarProcesos.inProgress = false;
    }
}

function renderTable(procesos) {
    const contenedor = document.getElementById('contenedor-tabla-procesos');
    if (!contenedor) return;

    // Evitar renders simultáneos - encolar el render siguiente
    if (isRendering) {
        clearTimeout(renderTimeout);
        renderTimeout = setTimeout(() => renderTable(procesos), 100);
        return;
    }

    isRendering = true;

    try {
        if (todosLosProcesos.length === 0) {
            contenedor.innerHTML = '<p>Esta lista está vacía. Agrega tu primer proceso para comenzar.</p>';
            return;
        }

        if (procesos.length === 0) {
            contenedor.innerHTML = '<p>No se encontraron procesos que coincidan con tu búsqueda.</p>';
            return;
        }

        const headers = Object.keys(todosLosProcesos[0]).filter(h => h !== '__row_index');
        console.log('Headers detectados:', headers);
        console.log('Primer proceso:', todosLosProcesos[0]);
        const isCallLog = activeSheetName === 'Llamadas';
        const tableClass = isCallLog ? 'tabla-procesos tabla-llamadas' : 'tabla-procesos';
        let tablaHTML = `<table class="${tableClass} content-fade-in"><thead><tr>`;

        const filtroCajaContainer = document.getElementById('filtro-caja-container');
        if (filtroCajaContainer) {
            filtroCajaContainer.style.display = (activeSheetName === 'Poderes' || isCallLog) ? 'none' : 'block';
        }

        headers.forEach(header => {
            const headerClass = isCallLog ? `col-${header.toLowerCase().replace(/ /g, '-')}` : '';
            tablaHTML += `<th class="${headerClass}">${header}</th>`;
        });
        tablaHTML += '</tr></thead><tbody id="tabla-cuerpo"></tbody></table>';

        contenedor.innerHTML = tablaHTML;

        if (activeSheetName !== 'Llamadas') {
            popularFiltroRapidoCajas();
        }

        const tablaCuerpo = document.getElementById('tabla-cuerpo');

        procesos.forEach((fila, index) => {
            const rowIndex = fila.__row_index;
            const row = tablaCuerpo.insertRow();
            row.id = `fila-${rowIndex}`;
            row.classList.add('row-fade-in');
            row.style.animationDelay = `${index * 30}ms`;

            if (fila['ESTADO ACTUAL']) {
                const estadoCompleto = fila['ESTADO ACTUAL'] || '';
                const estadoInfo = todosLosEstados.find(e => e.estado.trim() === estadoCompleto.trim());
                row.classList.add(`card-border-${estadoInfo ? estadoInfo.color : 'default'}`);
            }

            headers.forEach(header => {
                const cell = row.insertCell();
                const contenido = fila[header] || '';
                const headerClass = isCallLog ? `col-${header.toLowerCase().replace(/ /g, '-')}` : '';
                if (headerClass) cell.classList.add(headerClass);
                cell.dataset.label = header;
                cell.setAttribute('data-tooltip', 'true');

                if (header.trim() === 'RADICADO' && contenido) {
                    cell.innerHTML = `
                        <div class="radicado-cell-content">
                            <span class="radicado-text">${contenido}</span>
                            <span class="material-icons copy-icon" title="Copiar Radicado">content_copy</span>
                        </div>
                    `;
                } else if (header.trim() === 'ESTADO ACTUAL' && contenido) {
                    const estadoCompleto = contenido.trim();
                    const estadoInfo = todosLosEstados.find(e => e.estado.trim() === estadoCompleto);
                    const color = estadoInfo ? estadoInfo.color : 'default';
                    const emoji = estadoEmojiMap[color] || '⚪️';
                    cell.innerHTML = `<span class="estado-tag estado-${color}">${emoji} ${contenido}</span>`;
                } else {
                    cell.innerText = contenido;
                }
            });
        });

        tablaCuerpo.addEventListener('click', (e) => {
            const target = e.target;

            if (target.classList.contains('copy-icon')) {
                const radicadoText = target.parentElement.querySelector('.radicado-text').innerText;
                navigator.clipboard.writeText(radicadoText).then(() => {
                    target.innerText = 'done';
                    target.style.color = 'var(--color-exito)';
                    setTimeout(() => {
                        target.innerText = 'content_copy';
                        target.style.color = '';
                    }, 1500);
                }).catch(err => {
                    console.error('Error al copiar el radicado: ', err);
                    alert('No se pudo copiar el texto.');
                });
                return;
            }

            const fila = target.closest('tr');
            if (fila && fila.id.startsWith('fila-')) {
                // No procesar si la fila se está eliminando
                if (fila.dataset.isRemoving === 'true') return;
                const rowIndex = parseInt(fila.id.replace('fila-', ''));
                abrirModalParaEditar(rowIndex);
            }
        }, { once: false });
    } finally {
        isRendering = false;
    }
}

function filtrarPorCaja(numeroCaja) {
    const filtroLabel = document.getElementById('filtro-caja-label');
    const inputBusqueda = document.getElementById('input-busqueda');
    if (inputBusqueda) inputBusqueda.value = '';

    // Guardar el filtro activo
    filtroActivoCaja = numeroCaja || null;

    if (!numeroCaja) {
        renderTable(todosLosProcesos);
        if (filtroLabel) filtroLabel.textContent = 'Filtrar por Caja';
        return;
    }

    const procesosFiltrados = todosLosProcesos.filter(p =>
        String(p['CAJA']) === String(numeroCaja)
    );

    if (filtroLabel) filtroLabel.textContent = `Caja ${numeroCaja}`;
    renderTable(procesosFiltrados);
}

function abrirModalParaAgregar() {
    const modalTitle = document.getElementById('modal-title');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    if (activeSheetName === 'Llamadas') {
        abrirModalParaAgregarLlamada();
        return;
    }

    modalTitle.innerText = "Agregar Nuevo Proceso";

    let formHTML;
    if (activeSheetName === 'Poderes') {
        formHTML = `
            <div class="modal-form">
                <div class="form-group full-width"><label for="modal-nombre">Nombre (*)</label><input type="text" id="modal-nombre"></div>
                <div class="form-group full-width"><label for="modal-tipo-proceso">Tipo de Proceso (*)</label><input type="text" id="modal-tipo-proceso"></div>
            </div>`;
    } else {
        formHTML = `
            <div class="modal-form">
                <div class="form-group"><label for="modal-lugar-caja">Caja (*)</label><select id="modal-lugar-caja"></select></div>
                <div class="form-group"><label for="modal-numero-caja">No. (*)</label><input type="number" id="modal-numero-caja" min="0" disabled></div>
                <div class="form-group full-width"><label for="modal-nombre">Nombre (*)</label><input type="text" id="modal-nombre"></div>
                <div class="form-group full-width"><label for="modal-tipo-proceso">Tipo de Proceso (*)</label><input type="text" id="modal-tipo-proceso"></div>
                <div class="form-group full-width"><label for="modal-radicado">Radicado (*)</label><input type="text" id="modal-radicado"></div>
                <div class="form-group full-width checkbox-group">
                    <input type="checkbox" id="modal-proceso-especial">
                    <label for="modal-proceso-especial">Marcar si es un proceso especial (Ej: Tutela, Recurso, sin radicado)</label>
                </div>
                <div class="form-group full-width"><label for="modal-estado">Estado Actual del Proceso</label><select id="modal-estado"></select></div>
                <div class="form-group full-width"><label for="modal-anotaciones">Anotaciones</label><textarea id="modal-anotaciones"></textarea></div>
            </div>`;
    }

    modalContent.innerHTML = formHTML;

    if (activeSheetName !== 'Poderes') {
        const defaultLugarCaja = (activeSheetName === 'Procesos Particulares') ? '10' : '';
        popularSelectorCajas('modal-lugar-caja', defaultLugarCaja);
        popularSelectorEstados('modal-estado');
        document.getElementById('modal-lugar-caja').addEventListener('change', (e) => {
            sugerirSiguienteNumeroCaja(e.target.value, activeSheetName);
        });
        if (defaultLugarCaja) {
            sugerirSiguienteNumeroCaja(defaultLugarCaja, activeSheetName);
        }
        setupProcesoEspecialListener();
    }

    modalActions.innerHTML = `<button id="modal-cancel" class="btn btn-secondary">Cancelar</button> <button id="modal-save" class="btn btn-success">Guardar Proceso</button>`;

    modalActions.querySelector('#modal-cancel').addEventListener('click', cerrarModal);
    modalActions.querySelector('#modal-save').addEventListener('click', manejarAgregarProceso);

    document.getElementById('modal-container').classList.remove('hidden');
}

function sugerirSiguienteNumeroCaja(lugarCaja, sheetName) {
    const numeroCajaInput = document.getElementById('modal-numero-caja');
    if (!numeroCajaInput) return;

    if (!lugarCaja) {
        numeroCajaInput.value = '';
        numeroCajaInput.disabled = true;
        return;
    }

    const procesos = loadFromLocalStorage(`cache_procesos_${sheetName}`) || [];

    const numerosUsados = procesos
        .filter(p => String(p['CAJA']) === String(lugarCaja) && p['No.'])
        .map(p => parseInt(p['No.'], 10))
        .filter(n => !isNaN(n))
        .sort((a, b) => a - b);

    let siguienteNumero = 1;
    for (const numero of numerosUsados) {
        if (numero === siguienteNumero) {
            siguienteNumero++;
        } else {
            break;
        }
    }

    numeroCajaInput.value = siguienteNumero;
    numeroCajaInput.disabled = false;
}

function abrirModalParaEditar(rowIndex) {
    const proceso = todosLosProcesos.find(p => p.__row_index === rowIndex);
    if (!proceso) return;

    const modalTitle = document.getElementById('modal-title');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    const isArchived = activeSheetName === 'Archivados';
    const isPoder = activeSheetName === 'Poderes';
    const isCallLog = activeSheetName === 'Llamadas';

    let actionButtons = '';
    if (isArchived) {
        actionButtons = `
            <button id="modal-unarchive" class="btn btn-success">Restaurar</button>
            <button id="modal-delete" class="btn btn-danger">Eliminar Permanentemente</button>
            <div style="flex-grow: 1;"></div>
            <button id="modal-cancel" class="btn btn-secondary">Cerrar</button>
        `;
    } else {
        let promoteButtonHTML = isPoder
            ? `<button id="modal-promote" class="btn btn-primary">Promover Proceso</button>`
            : '';
        let callButtonHTML = (!isPoder && !isArchived)
            ? `<button id="modal-call" class="btn btn-secondary" title="Registrar Llamada"><span class="material-icons">call</span></button>`
            : '';
        let archiveButtonHTML = (activeSheetName === 'Procesos Institucionales' || activeSheetName === 'Procesos Particulares')
            ? `<button id="modal-archive" class="btn btn-warning">Archivar</button>`
            : '';
        const saveButtonHTML = !isCallLog ? '<button id="modal-save" class="btn btn-success">Guardar Cambios</button>' : '';

        actionButtons = `
            ${promoteButtonHTML}
            ${callButtonHTML}
            ${archiveButtonHTML}
            <button id="modal-delete" class="btn btn-danger">Eliminar</button>
            <div style="flex-grow: 1;"></div>
            <button id="modal-cancel" class="btn btn-secondary">Cancelar</button>
            ${saveButtonHTML}
        `;
    }

    modalTitle.innerText = isArchived ? `Viendo Proceso Archivado: ${proceso.NOMBRE || 'N/A'}` : `Editando Proceso: ${proceso.NOMBRE || 'N/A'}`;

    let formHTML;
    if (isCallLog) {
        modalTitle.innerText = `Editando Registro de Llamada`;
        formHTML = `
            <div class="modal-form">
                <div class="form-group full-width"><label>Proceso</label><input type="text" value="${proceso.NOMBRE || ''} (Rad: ${proceso.RADICADO || 'N/A'})" readonly></div>
                <div class="form-group full-width"><label for="modal-detalles-llamada">Detalles de la Llamada</label><textarea id="modal-detalles-llamada">${proceso['DETALLES DE LA LLAMADA'] || ''}</textarea></div>
                <div class="form-group full-width"><label>Fecha de Registro</label><input type="text" value="${proceso['FECHA DE LLAMADA'] || ''}" readonly></div>
            </div>`;
    } else if (isPoder) {
        formHTML = `
            <div class="modal-form">
                <div class="form-group full-width"><label for="modal-nombre">Nombre (*)</label><input type="text" id="modal-nombre" value="${proceso.NOMBRE || ''}"></div>
                <div class="form-group full-width"><label for="modal-tipo-proceso">Tipo de Proceso (*)</label><input type="text" id="modal-tipo-proceso" value="${proceso['TIPO DE PROCESO'] || ''}"></div>
            </div>`;
    } else {
        const esEspecial = !proceso.RADICADO || !/^\d+$/.test(proceso.RADICADO);
        const readOnlyAttr = isArchived ? 'readonly' : '';
        const disabledAttr = isArchived ? 'disabled' : '';
        formHTML = `
            <div class="modal-form">
                <div class="form-group"><label for="modal-numero-caja">No. (*)</label><input type="number" id="modal-numero-caja" value="${proceso['No.'] || ''}" min="0" ${readOnlyAttr}></div>
                <div class="form-group"><label for="modal-lugar-caja">Caja (*)</label><select id="modal-lugar-caja" ${disabledAttr}></select></div>
                <div class="form-group full-width"><label for="modal-nombre">Nombre (*)</label><input type="text" id="modal-nombre" value="${proceso.NOMBRE || ''}" ${readOnlyAttr}></div>
                <div class="form-group full-width"><label for="modal-tipo-proceso">Tipo de Proceso (*)</label><input type="text" id="modal-tipo-proceso" value="${proceso['TIPO DE PROCESO'] || ''}" ${readOnlyAttr}></div>
                <div class="form-group full-width"><label for="modal-radicado">Radicado (*)</label><input type="text" id="modal-radicado" value="${proceso.RADICADO || ''}" ${esEspecial || isArchived ? 'disabled' : ''}></div>
                <div class="form-group full-width checkbox-group">
                    <input type="checkbox" id="modal-proceso-especial" ${esEspecial ? 'checked' : ''} ${disabledAttr}>
                    <label for="modal-proceso-especial">Marcar si es un proceso especial (Ej: Tutela, Recurso, sin radicado)</label>
                </div>
                <div class="form-group full-width"><label for="modal-estado">Estado Actual del Proceso</label><select id="modal-estado" ${disabledAttr}></select></div><div class="form-group"><label for="modal-ultima-actualizacion">Última Actualización</label><input type="text" id="modal-ultima-actualizacion" value="${proceso['FECHA ÚLT.'] || 'N/A'}" readonly></div>
                <div class="form-group full-width"><label for="modal-anotaciones">Anotaciones</label><textarea id="modal-anotaciones" ${readOnlyAttr}>${proceso.ANOTACIONES || ''}</textarea></div>
            </div>`;
    }
    modalContent.innerHTML = formHTML;

    if (!isPoder && !isCallLog) {
        let lugarCajaValue = proceso['CAJA'];
        if (activeSheetName === 'Procesos Particulares' && (!lugarCajaValue || lugarCajaValue.trim() === '')) {
            lugarCajaValue = '10';
        }
        popularSelectorCajas('modal-lugar-caja', lugarCajaValue);
        popularSelectorEstados('modal-estado', proceso['ESTADO ACTUAL']);
    }

    if (!isArchived && !isPoder && !isCallLog) {
        setupProcesoEspecialListener();
    }

    modalActions.innerHTML = actionButtons;

    modalActions.querySelector('#modal-cancel').addEventListener('click', cerrarModal);

    if (isArchived) {
        modalActions.querySelector('#modal-unarchive').addEventListener('click', () => solicitarDesarchivadoUI(rowIndex));
        modalActions.querySelector('#modal-delete').addEventListener('click', () => solicitarEliminacionUI(rowIndex));
    } else {
        modalActions.querySelector('#modal-delete').addEventListener('click', () => {
            isCallLog ? solicitarEliminacionLlamadaUI(rowIndex) : solicitarEliminacionUI(rowIndex);
        });

        const saveBtn = modalActions.querySelector('#modal-save');
        if (saveBtn) saveBtn.addEventListener('click', () => manejarGuardadoCambios(rowIndex));

        const promoteBtn = modalActions.querySelector('#modal-promote');
        if (promoteBtn) promoteBtn.addEventListener('click', () => abrirModalParaPromover(rowIndex));

        const callBtn = modalActions.querySelector('#modal-call');
        if (callBtn) callBtn.addEventListener('click', () => abrirModalParaLlamada(rowIndex));

        const archiveBtn = modalActions.querySelector('#modal-archive');
        if (archiveBtn) archiveBtn.addEventListener('click', () => solicitarArchivadoUI(rowIndex));
    }

    document.getElementById('modal-container').classList.remove('hidden');
}

function manejarGuardadoCambios(rowIndex) {
    let datosParaActualizar;
    let camposObligatoriosBase;

    if (activeSheetName === 'Llamadas') {
        const detalles = document.getElementById('modal-detalles-llamada').value.trim();
        if (!detalles) { showCustomAlert("Los detalles de la llamada no pueden estar vacíos.", "Error"); return; }
        actualizarRegistroLlamada(rowIndex, detalles);
        return;
    }

    if (activeSheetName === 'Poderes') {
        datosParaActualizar = {
            'NOMBRE': document.getElementById('modal-nombre').value.trim(),
            'TIPO DE PROCESO': document.getElementById('modal-tipo-proceso').value.trim()
        };
        camposObligatoriosBase = ['NOMBRE', 'TIPO DE PROCESO'];
    } else {
        datosParaActualizar = {
            'No.': document.getElementById('modal-numero-caja').value.trim(),
            'CAJA': document.getElementById('modal-lugar-caja').value.trim(),
            'NOMBRE': document.getElementById('modal-nombre').value.trim(),
            'TIPO DE PROCESO': document.getElementById('modal-tipo-proceso').value.trim(),
            'RADICADO': document.getElementById('modal-radicado').value.trim(),
            'ESTADO ACTUAL': document.getElementById('modal-estado').value.trim(),
            'ANOTACIONES': document.getElementById('modal-anotaciones').value.trim()
        };
        camposObligatoriosBase = ['NOMBRE', 'TIPO DE PROCESO', 'No.', 'CAJA'];
    }

    for (const campo of camposObligatoriosBase) {
        if (!datosParaActualizar[campo]) {
            showCustomAlert(`El campo '${campo}' es obligatorio.`, "Error de Validación");
            return;
        }
    }

    if (datosParaActualizar['No.'] && !/^\d+$/.test(datosParaActualizar['No.'])) {
        showCustomAlert("El campo 'No.' solo debe contener números enteros no negativos.", "Error de Validación");
        return;
    }

    if (activeSheetName !== 'Poderes') {
        const esEspecial = document.getElementById('modal-proceso-especial').checked;
        if (!esEspecial) {
            if (!datosParaActualizar['RADICADO']) {
                showCustomAlert("El campo 'RADICADO' es obligatorio para procesos normales.", "Error de Validación"); return;
            }
            if (!/^\d+$/.test(datosParaActualizar['RADICADO'])) {
                showCustomAlert("El campo 'RADICADO' debe contener solo números no negativos para procesos normales.", "Error de Validación"); return;
            }
        }
    }

    guardarCambiosProceso(rowIndex, datosParaActualizar);
}

function manejarAgregarProceso() {
    let nuevoProceso;
    let camposObligatoriosBase;

    if (activeSheetName === 'Llamadas') {
        const procesoSeleccionado = document.getElementById('modal-proceso-llamada').value;
        const detalles = document.getElementById('modal-detalles-llamada').value.trim();
        if (!procesoSeleccionado) { showCustomAlert("Debe seleccionar un proceso para registrar la llamada.", "Error"); return; }
        if (!detalles) { showCustomAlert("Los detalles de la llamada no pueden estar vacíos.", "Error"); return; }

        const procesoObj = JSON.parse(procesoSeleccionado);
        registrarLlamada(procesoObj, detalles);
        return;
    }

    if (activeSheetName === 'Poderes') {
        nuevoProceso = {
            'NOMBRE': document.getElementById('modal-nombre').value.trim(),
            'TIPO DE PROCESO': document.getElementById('modal-tipo-proceso').value.trim(),
        };
        camposObligatoriosBase = ['NOMBRE', 'TIPO DE PROCESO'];
    } else {
        nuevoProceso = {
            'No.': document.getElementById('modal-numero-caja').value.trim(),
            'CAJA': document.getElementById('modal-lugar-caja').value.trim(),
            'NOMBRE': document.getElementById('modal-nombre').value.trim(),
            'TIPO DE PROCESO': document.getElementById('modal-tipo-proceso').value.trim(),
            'RADICADO': document.getElementById('modal-radicado').value.trim(),
            'ESTADO ACTUAL': document.getElementById('modal-estado').value.trim(),
            'ANOTACIONES': document.getElementById('modal-anotaciones').value.trim()
        };
        camposObligatoriosBase = ['No.', 'CAJA', 'NOMBRE', 'TIPO DE PROCESO'];
    }

    const targetSheet = activeSheetName;

    for (const campo of camposObligatoriosBase) {
        if (!nuevoProceso[campo]) {
            showCustomAlert(`Por favor, complete todos los campos marcados con (*), incluyendo '${campo}'.`, "Error de Validación"); return;
        }
    }

    if (nuevoProceso['No.'] && !/^\d+$/.test(nuevoProceso['No.'])) {
        showCustomAlert("El campo 'No.' solo debe contener números enteros no negativos.", "Error de Validación"); return;
    }

    if (targetSheet !== 'Poderes') {
        const esEspecial = document.getElementById('modal-proceso-especial').checked;
        if (!esEspecial) {
            if (!nuevoProceso['RADICADO']) {
                showCustomAlert("El campo 'RADICADO' es obligatorio para procesos normales.", "Error de Validación"); return;
            }
            if (!/^\d+$/.test(nuevoProceso['RADICADO'])) {
                showCustomAlert("El campo 'RADICADO' debe contener solo números no negativos para procesos normales.", "Error de Validación"); return;
            }
        }
    }

    agregarNuevoProceso(nuevoProceso);
}

async function solicitarEliminacionUI(rowIndex) {
    const confirmado = await showCustomConfirm(
        "¿Estás seguro de que quieres eliminar este proceso? Esta acción no se puede deshacer y el registro se borrará permanentemente.",
        "Confirmar Eliminación"
    );
    if (confirmado) {
        // Marcar la fila como eliminándose para evitar interacciones
        const row = document.getElementById(`fila-${rowIndex}`);
        if (row) {
            row.classList.add('removing');
            row.style.opacity = '0.5';
            row.style.pointerEvents = 'none';
        }
        solicitarEliminacion(rowIndex);
    }
}

async function solicitarEliminacionLlamadaUI(rowIndex) {
    const confirmado = await showCustomConfirm(
        "¿Estás seguro de que quieres eliminar este registro de llamada? Esta acción es permanente.",
        "Confirmar Eliminación"
    );
    if (confirmado) {
        // Marcar la fila como eliminándose para evitar interacciones
        const row = document.getElementById(`fila-${rowIndex}`);
        if (row) {
            row.classList.add('removing');
            row.style.opacity = '0.5';
            row.style.pointerEvents = 'none';
        }
        solicitarEliminacionLlamada(rowIndex);
    }
}

async function solicitarDesarchivadoUI(rowIndex) {
    const proceso = todosLosProcesos.find(p => p.__row_index === rowIndex);
    if (!proceso) return;

    const modalTitle = document.getElementById('modal-title');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    modalTitle.innerText = `Restaurar Proceso: ${proceso.NOMBRE || 'N/A'}`;

    modalContent.innerHTML = `
        <div id="restore-error-message" class="feedback-message" style="color: red; margin-bottom: 15px;"></div>
        <div class="modal-form">
            <div class="form-group">
                <label for="modal-target-sheet">Restaurar a (*)</label>
                <select id="modal-target-sheet">
                    <option value="Procesos Institucionales">Institucionales</option>
                    <option value="Procesos Particulares">Particulares</option>
                </select>
            </div>
            <div class="form-group"></div>
            <div class="form-group">
                <label for="modal-numero-caja">No. (*)</label>
                <input type="number" id="modal-numero-caja" value="${proceso['No.'] || ''}" min="0" readonly>
            </div>
            <div class="form-group">
                <label for="modal-lugar-caja">Caja (*)</label>
                <input type="text" id="modal-lugar-caja" value="${proceso['CAJA'] || ''}" readonly>
            </div>
        </div>`;

    modalActions.innerHTML = `<button id="modal-cancel" class="btn btn-secondary">Cancelar</button> <button id="modal-restore" class="btn btn-success">Restaurar</button>`;

    modalActions.querySelector('#modal-cancel').addEventListener('click', cerrarModal);
    modalActions.querySelector('#modal-restore').addEventListener('click', async () => {
        const targetSheet = document.getElementById('modal-target-sheet').value;
        const numCaja = document.getElementById('modal-numero-caja').value.trim();
        const lugarCaja = document.getElementById('modal-lugar-caja').value.trim();

        if (!numCaja || !lugarCaja) {
            document.getElementById('restore-error-message').textContent = "Debe proporcionar un número y lugar de caja.";
            return;
        }

        solicitarDesarchivado(targetSheet, rowIndex, numCaja, lugarCaja);
    });
}

async function solicitarArchivadoUI(rowIndex) {
    const confirmado = await showCustomConfirm(
        "Esta acción moverá el proceso a la hoja de 'Archivados' y lo eliminará de la lista actual. Podrás restaurarlo más tarde si lo necesitas.",
        "¿Archivar este proceso?"
    );
    if (confirmado) {
        solicitarArchivado(rowIndex);
    }
}

function abrirModalParaLlamada(rowIndex) {
    const proceso = todosLosProcesos.find(p => p.__row_index === rowIndex);
    if (!proceso) return;

    const modal = document.getElementById('alert-modal-container');
    const modalTitle = document.getElementById('alert-modal-title');
    const modalMessage = document.getElementById('alert-modal-message');
    const modalActions = document.getElementById('alert-modal-actions');

    modalTitle.textContent = 'Registrar Llamada';
    modalMessage.innerHTML = `
        <p style="text-align: left; margin-bottom: 15px;">
            Registrando llamada para el proceso de: <br>
            <strong>${proceso.NOMBRE}</strong> <br>
            <small>Radicado: ${proceso.RADICADO || 'N/A'}</small>
        </p>
        <div class="form-group" style="text-align: left;">
            <label for="call-details">Detalles de la llamada:</label>
            <textarea id="call-details" style="width: 100%; min-height: 120px; resize: vertical;"></textarea>
        </div>
    `;

    modalActions.innerHTML = `
        <button id="call-cancel-btn" class="btn btn-secondary">Cancelar</button>
        <button id="call-save-btn" class="btn btn-success">Guardar Registro</button>
    `;

    modal.classList.remove('hidden');

    document.getElementById('call-save-btn').onclick = () => {
        const detalles = document.getElementById('call-details').value.trim();
        if (!detalles) {
            alert("Por favor, ingrese los detalles de la llamada.");
            return;
        }
        modal.classList.add('hidden');
        registrarLlamada(proceso, detalles);
    };

    document.getElementById('call-cancel-btn').onclick = () => modal.classList.add('hidden');
}

async function abrirModalParaAgregarLlamada() {
    const modalTitle = document.getElementById('modal-title');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    modalTitle.innerText = "Registrar Nueva Llamada";

    const procesosInstitucionales = loadFromLocalStorage('cache_procesos_Procesos Institucionales') || [];
    const procesosParticulares = loadFromLocalStorage('cache_procesos_Procesos Particulares') || [];
    const todosLosProcesosActivos = procesosInstitucionales.concat(procesosParticulares);

    let opcionesProcesos = '<option value="">-- Seleccione un proceso --</option>';
    todosLosProcesosActivos.sort((a, b) => a.NOMBRE.localeCompare(b.NOMBRE)).forEach(p => {
        opcionesProcesos += `<option value='${JSON.stringify(p)}'>${p.NOMBRE} (Rad: ${p.RADICADO || 'N/A'})</option>`;
    });

    modalContent.innerHTML = `
        <div class="modal-form">
            <div class="form-group full-width">
                <label for="modal-proceso-llamada">Proceso (*)</label>
                <select id="modal-proceso-llamada">${opcionesProcesos}</select>
            </div>
            <div class="form-group full-width">
                <label for="modal-detalles-llamada">Detalles de la Llamada (*)</label>
                <textarea id="modal-detalles-llamada" style="min-height: 150px;"></textarea>
            </div>
        </div>
    `;

    modalActions.innerHTML = `
        <button id="modal-cancel" class="btn btn-secondary">Cancelar</button>
        <button id="modal-save" class="btn btn-success">Registrar Llamada</button>
    `;

    modalActions.querySelector('#modal-cancel').addEventListener('click', cerrarModal);
    modalActions.querySelector('#modal-save').addEventListener('click', manejarAgregarProceso);
    document.getElementById('modal-container').classList.remove('hidden');
}

function abrirModalParaPromover(rowIndex) {
    const proceso = todosLosProcesos.find(p => p.__row_index === rowIndex);
    if (!proceso) return;

    const modalTitle = document.getElementById('modal-title');
    const modalContent = document.getElementById('modal-content');
    const modalActions = document.getElementById('modal-actions');

    modalTitle.innerText = `Promover Poder: ${proceso.NOMBRE || 'N/A'}`;

    modalContent.innerHTML = `
        <div class="modal-form">
            <div class="form-group full-width">
                <label for="modal-target-sheet">Promover a (*)</label>
                <select id="modal-target-sheet">
                    <option value="Procesos Institucionales">Institucionales</option>
                    <option value="Procesos Particulares">Particulares</option>
                </select>
            </div>
            <div class="form-group"><label for="modal-lugar-caja">Caja (*)</label><select id="modal-lugar-caja"></select></div>
            <div class="form-group"><label for="modal-numero-caja">No. (*)</label><input type="number" id="modal-numero-caja" min="0" disabled></div>
            <div class="form-group full-width"><label for="modal-nombre">Nombre (*)</label><input type="text" id="modal-nombre" value="${proceso.NOMBRE || ''}" readonly></div>
            <div class="form-group full-width"><label for="modal-tipo-proceso">Tipo de Proceso (*)</label><input type="text" id="modal-tipo-proceso" value="${proceso['TIPO DE PROCESO'] || ''}" readonly></div>
            <div class="form-group full-width"><label for="modal-radicado">Radicado (*)</label><input type="text" id="modal-radicado"></div>
            <div class="form-group full-width checkbox-group">
                <input type="checkbox" id="modal-proceso-especial">
                <label for="modal-proceso-especial">Marcar si es un proceso especial</label>
            </div>
            <div class="form-group full-width"><label for="modal-estado">Estado Actual del Proceso</label><select id="modal-estado"></select></div>
            <div class="form-group full-width"><label for="modal-anotaciones">Anotaciones</label><textarea id="modal-anotaciones"></textarea></div>
        </div>`;

    popularSelectorCajas('modal-lugar-caja');
    popularSelectorEstados('modal-estado');
    document.getElementById('modal-lugar-caja').addEventListener('change', (e) => {
        const targetSheet = document.getElementById('modal-target-sheet').value;
        sugerirSiguienteNumeroCaja(e.target.value, targetSheet);
    });
    document.getElementById('modal-target-sheet').addEventListener('change', (e) => {
        const lugarCaja = document.getElementById('modal-lugar-caja').value;
        sugerirSiguienteNumeroCaja(lugarCaja, e.target.value);
    });
    setupProcesoEspecialListener();

    modalActions.innerHTML = `<button id="modal-cancel" class="btn btn-secondary">Cancelar</button> <button id="modal-save-promotion" class="btn btn-success">Guardar y Promover</button>`;

    modalActions.querySelector('#modal-cancel').addEventListener('click', cerrarModal);
    modalActions.querySelector('#modal-save-promotion').addEventListener('click', () => manejarGuardadoPromocion(rowIndex));
}

function manejarGuardadoPromocion(sourceRowIndex) {
    const datosNuevos = {
        'No.': document.getElementById('modal-numero-caja').value.trim(),
        'CAJA': document.getElementById('modal-lugar-caja').value.trim(),
        'NOMBRE': document.getElementById('modal-nombre').value.trim(),
        'TIPO DE PROCESO': document.getElementById('modal-tipo-proceso').value.trim(),
        'RADICADO': document.getElementById('modal-radicado').value.trim(),
        'ESTADO ACTUAL': document.getElementById('modal-estado').value.trim(),
        'ANOTACIONES': document.getElementById('modal-anotaciones').value.trim()
    };

    const camposObligatoriosBase = ['NOMBRE', 'TIPO DE PROCESO', 'No.', 'CAJA'];
    for (const campo of camposObligatoriosBase) {
        if (!datosNuevos[campo]) {
            showCustomAlert(`Por favor, complete todos los campos marcados con (*), incluyendo '${campo}'.`, "Error de Validación"); return;
        }
    }

    if (datosNuevos['No.'] && !/^\d+$/.test(datosNuevos['No.'])) {
        showCustomAlert("El campo 'No.' solo debe contener números enteros no negativos.", "Error de Validación"); return;
    }

    const esEspecial = document.getElementById('modal-proceso-especial').checked;
    if (!esEspecial) {
        if (!datosNuevos['RADICADO']) {
            showCustomAlert("El campo 'RADICADO' es obligatorio para procesos normales.", "Error de Validación"); return;
        }
        if (!/^\d+$/.test(datosNuevos['RADICADO'])) {
            showCustomAlert("El campo 'RADICADO' debe contener solo números no negativos para procesos normales.", "Error de Validación"); return;
        }
    }

    guardarPromocion(sourceRowIndex, datosNuevos);
}

async function popularSelectorCajas(selectorId, valorSeleccionado = '') {
    const selector = document.getElementById(selectorId);
    if (!selector) return;

    if (todasLasCajas.length === 0) {
        console.log("Caché de cajas vacío. Forzando recarga para el modal...");
        const respuesta = await getBoxes(true);
        if (manejarRespuesta(respuesta)) todasLasCajas = respuesta.data;
        else { selector.innerHTML = '<option value="">Error al cargar cajas</option>'; return; }
    }

    selector.innerHTML = '<option value="">Seleccione una caja</option>';
    todasLasCajas.forEach(caja => {
        const selected = String(caja) === String(valorSeleccionado) ? 'selected' : '';
        selector.innerHTML += `<option value="${caja}" ${selected}>${caja}</option>`;
    });
}

function popularFiltroRapidoCajas() {
    const lista = document.getElementById('filtro-caja-lista');
    const filtroModal = document.getElementById('filtro-caja-modal');
    const filtroBtn = document.getElementById('filtro-caja-btn');
    if (!lista) return;

    const cajasUsadas = [...new Set(
        todosLosProcesos
            .map(p => p['CAJA'])
            .filter(caja => caja && caja.trim() !== '')
    )].sort((a, b) => Number(a) - Number(b));

    lista.innerHTML = '<li data-caja="">Ver Todas las Cajas</li>';
    cajasUsadas.forEach(caja => {
        const li = document.createElement('li');
        li.textContent = `Caja ${caja}`;
        li.dataset.caja = caja;
        lista.appendChild(li);
    });

    lista.querySelectorAll('li').forEach(item => {
        item.addEventListener('click', () => {
            filtrarPorCaja(item.dataset.caja);
            filtroModal.classList.add('hidden');
            filtroBtn.setAttribute('aria-expanded', 'false');
        });
    });
}

async function popularSelectorEstados(selectorId, valorSeleccionado = '') {
    const selector = document.getElementById(selectorId);
    if (!selector) return;

    if (todosLosEstados.length === 0) {
        console.log("Caché de estados vacío. Forzando recarga para el modal...");
        await cargarYCachearEstados(true);
    }

    if (todosLosEstados.length === 0) { selector.innerHTML = '<option value="">Error al cargar estados</option>'; return; }

    const colorOrder = {
        'verde': 1, 'amarillo': 2, 'rojo': 3, 'azul': 4, 'morado': 5, 'default': 6
    };

    const estadosOrdenados = [...todosLosEstados].sort((a, b) => {
        const orderA = colorOrder[a.color] || 99;
        const orderB = colorOrder[b.color] || 99;
        if (orderA !== orderB) return orderA - orderB;
        return a.estado.localeCompare(b.estado);
    });

    selector.innerHTML = '<option value="">Seleccione un estado</option>';
    estadosOrdenados.forEach(estadoInfo => {
        const estado = estadoInfo.estado;
        const color = estadoInfo.color || 'default';
        const emoji = estadoEmojiMap[color];
        const selected = estado.trim() === valorSeleccionado.trim() ? 'selected' : '';
        selector.innerHTML += `<option value="${estado}" ${selected}>${emoji} ${estado}</option>`;
    });
}