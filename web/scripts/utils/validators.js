// =========================================================================
//  UTILIDADES - VALIDADORES
// =========================================================================
// Funciones de validación reutilizables

function isNotEmpty(value) {
    return value && value.trim().length > 0;
}

function isNumber(value) {
    return !isNaN(value) && value !== '';
}

function isValidEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
}

function isValidRadicado(radicado) {
    return /^\d{10,23}$/.test(radicado.replace(/\s/g, ''));
}

function isValidBoxNumber(boxNum) {
    return isNumber(boxNum) && parseInt(boxNum) > 0 && parseInt(boxNum) < 1000;
}

function isValidDate(dateString) {
    const date = new Date(dateString);
    return date instanceof Date && !isNaN(date);
}

function validateField(value, fieldName, rules = {}) {
    if (rules.required && !isNotEmpty(value)) {
        return `${fieldName} es requerido`;
    }
    
    if (rules.minLength && value.length < rules.minLength) {
        return `${fieldName} debe tener al menos ${rules.minLength} caracteres`;
    }
    
    if (rules.maxLength && value.length > rules.maxLength) {
        return `${fieldName} no debe exceder ${rules.maxLength} caracteres`;
    }
    
    if (rules.pattern && !rules.pattern.test(value)) {
        return `${fieldName} tiene un formato inválido`;
    }
    
    return null;
}

function validateForm(formData, schema) {
    const errors = {};
    
    for (const [field, rules] of Object.entries(schema)) {
        const error = validateField(formData[field] || '', field, rules);
        if (error) errors[field] = error;
    }
    
    return Object.keys(errors).length === 0 ? null : errors;
}
