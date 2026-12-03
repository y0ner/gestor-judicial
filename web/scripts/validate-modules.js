/**
 * ============================================
 * MODULE VALIDATION SCRIPT
 * ============================================
 * 
 * This script validates that all required services and utilities are loaded
 * and accessible in the global scope. Run this after page load to ensure
 * no modules are missing or have syntax errors.
 * 
 * Usage: Add to index.html AFTER all service/util scripts
 * Then check console output for validation results.
 */

function validateModules() {
    const report = {
        timestamp: new Date().toISOString(),
        errors: [],
        warnings: [],
        success: []
    };

    // Utilities validation
    const utilities = [
        { name: 'Validators', functions: ['isNotEmpty', 'isNumber', 'isValidEmail', 'isValidRadicado', 'validateField', 'validateForm'] },
        { name: 'Formatters', functions: ['formatDate', 'formatDateTime', 'formatNumber', 'formatCurrency', 'capitalize', 'truncate', 'slugify'] },
        { name: 'Cache Manager', functions: ['getFromCache', 'setCache', 'clearCache', 'getCacheKey', 'getCacheStats', 'clearExpiredCache'] }
    ];

    // Services validation
    const services = [
        { name: 'DOM Service', functions: ['getElementById', 'querySelector', 'addClass', 'removeClass', 'toggleClass', 'setValue', 'getValue', 'show', 'hide'] },
        { name: 'Loader Service', functions: ['showLoader', 'hideLoader'] },
        { name: 'Modal Service', functions: ['cerrarModal', 'abrirModal', 'mostrarModalAlerta', 'mostrarModalConfirmacion', 'setModalTitle', 'clearModalFields'] },
        { name: 'Procesos API', functions: ['getProcesos', 'addProceso', 'updateProceso', 'deleteProceso', 'moveProceso', 'promoteProcess', 'restoreProcess', 'compareRadicados'] },
        { name: 'Tareas API', functions: ['getTareas', 'addTarea', 'updateTareaStatus', 'deleteTarea'] },
        { name: 'Llamadas API', functions: ['registerCall', 'updateCall', 'deleteCall'] },
        { name: 'Config API', functions: ['getBoxes', 'addBox', 'getStates', 'addState', 'getConfig', 'saveConfig'] },
        { name: 'General API', functions: ['getHistorial', 'openFile', 'listPDFs', 'extractRadicados', 'startAutoBot', 'startInitialDataLoad'] }
    ];

    // Validate utilities
    utilities.forEach(util => {
        util.functions.forEach(fn => {
            if (typeof window[fn] === 'function') {
                report.success.push(`✓ ${util.name}.${fn}()`);
            } else {
                report.errors.push(`✗ ${util.name}.${fn}() - NOT FOUND`);
            }
        });
    });

    // Validate services
    services.forEach(service => {
        service.functions.forEach(fn => {
            if (typeof window[fn] === 'function') {
                report.success.push(`✓ ${service.name}.${fn}()`);
            } else {
                report.errors.push(`✗ ${service.name}.${fn}() - NOT FOUND`);
            }
        });
    });

    // Check for legacy functions that should be deprecated
    const legacyFunctions = ['precargarDatosPesados', 'abrirPDF', 'comparar', 'cargarArchivosPDF', 'cargarHistorial', 'cargarTareas', 'cargarListadoProcesos'];
    legacyFunctions.forEach(fn => {
        if (typeof window[fn] === 'function') {
            report.warnings.push(`⚠ Legacy function still exists: ${fn}() - Consider using new services. See REFACTORING.md`);
        }
    });

    // Print report
    console.clear();
    console.log('%c=== MODULE VALIDATION REPORT ===', 'color: #4CAF50; font-weight: bold; font-size: 14px');
    console.log(`Timestamp: ${report.timestamp}`);
    console.log('');

    if (report.errors.length === 0) {
        console.log('%c✓ All required modules loaded successfully!', 'color: #4CAF50; font-weight: bold');
    } else {
        console.log(`%c✗ ${report.errors.length} ERRORS FOUND:`, 'color: #F44336; font-weight: bold');
        report.errors.forEach(err => console.log(`  ${err}`));
    }

    if (report.warnings.length > 0) {
        console.log(`%c⚠ ${report.warnings.length} WARNINGS:`, 'color: #FF9800; font-weight: bold');
        report.warnings.forEach(warn => console.log(`  ${warn}`));
    }

    console.log(`\n✓ ${report.success.length} functions validated`);
    console.log('');
    console.log('%c=== END REPORT ===', 'color: #4CAF50; font-weight: bold; font-size: 14px');

    return {
        isValid: report.errors.length === 0,
        report: report
    };
}

// Auto-validate on page load if not in production
if (typeof eel !== 'undefined') {
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(() => {
            const result = validateModules();
            if (!result.isValid) {
                console.error('Module validation failed! Check errors above.');
            }
        }, 500);
    });
}
