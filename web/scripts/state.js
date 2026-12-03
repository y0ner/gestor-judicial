// =========================================================================
//  ESTADO GLOBAL DE LA APLICACIÓN
// =========================================================================
// Este archivo centraliza todas las variables que mantienen el estado de la aplicación.
// Al estar en el ámbito global, son accesibles desde los demás scripts que se carguen después.

// --- Cachés de datos principales ---
let todosLosProcesos = []; // Contiene los procesos de la hoja (pestaña) activa.
let todasLasTareas = [];   // Contiene todas las tareas de la hoja 'Tareas'.
let todosLosEstados = []; // Contiene los tipos de estado de proceso (ej: 'Demanda admitida').
let todasLasCajas = [];   // Contiene los números de caja disponibles.

// --- Estado de la Interfaz de Usuario (UI) ---
let vistaActiva = 'principal'; // La vista que se está mostrando actualmente (ej: 'listado-procesos').
let activeSheetName = "Procesos Institucionales"; // La pestaña activa en la vista de procesos.

// --- Control de renders para evitar congelamiento ---
let renderTimeout = null; // Debounce timer para renders
let isRendering = false;  // Flag para evitar renders simultáneos

// --- Constantes y Configuraciones ---
const ALL_SHEET_NAMES = [
    "Procesos Institucionales",
    "Procesos Particulares",
    "Poderes",
    "Archivados",
    "Llamadas"
];

// Mapeo de colores a emojis para la visualización de estados.
const estadoEmojiMap = {
    'verde': '🟢',
    'amarillo': '🟡',
    'rojo': '🔴',
    'azul': '🔵',
    'morado': '🟣',
    'default': '⚪️'
};