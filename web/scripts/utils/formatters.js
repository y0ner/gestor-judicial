// =========================================================================
//  UTILIDADES - FORMATEADORES
// =========================================================================
// Funciones para formatear datos

function formatDate(date, locale = 'es-ES') {
    if (!date) return '';
    try {
        return new Date(date).toLocaleDateString(locale);
    } catch (e) {
        return date;
    }
}

function formatDateTime(date, locale = 'es-ES') {
    if (!date) return '';
    try {
        return new Date(date).toLocaleString(locale);
    } catch (e) {
        return date;
    }
}

function formatNumber(number, decimals = 0) {
    if (!number && number !== 0) return '';
    return Number(number).toFixed(decimals);
}

function formatCurrency(amount, currency = 'COP') {
    if (!amount && amount !== 0) return '';
    try {
        return new Intl.NumberFormat('es-ES', {
            style: 'currency',
            currency: currency
        }).format(amount);
    } catch (e) {
        return amount;
    }
}

function capitalize(str) {
    if (!str) return '';
    return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

function truncate(str, maxLength = 50) {
    if (!str) return '';
    return str.length > maxLength ? str.slice(0, maxLength) + '...' : str;
}

function slugify(str) {
    if (!str) return '';
    return str.toLowerCase().replace(/\s+/g, '-').replace(/[^\w-]/g, '');
}

function toUpperCase(str) {
    return str ? str.toUpperCase() : '';
}

function toLowerCase(str) {
    return str ? str.toLowerCase() : '';
}

function removeExtraSpaces(str) {
    return str ? str.replace(/\s+/g, ' ').trim() : '';
}
