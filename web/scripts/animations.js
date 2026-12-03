// =========================================================================
//  UTILIDADES DE ANIMACIONES DINÁMICAS
// =========================================================================
// Funciones para aplicar animaciones a elementos de forma dinámica

/**
 * Aplica una animación a un elemento
 * @param {HTMLElement} element - El elemento a animar
 * @param {string} animationName - Nombre de la animación CSS
 * @param {number} duration - Duración en milisegundos (opcional)
 */
function animateElement(element, animationName, duration = 400) {
    if (!element) return;
    
    element.style.animation = `${animationName} ${duration}ms cubic-bezier(0.34, 1.56, 0.64, 1) forwards`;
    
    setTimeout(() => {
        element.style.animation = '';
    }, duration);
}

/**
 * Aplica efecto de entrada a múltiples elementos con retraso escalonado
 * @param {NodeList|Array} elements - Los elementos a animar
 * @param {string} animationName - Nombre de la animación
 * @param {number} delayIncrement - Incremento de retraso entre elementos (ms)
 */
function staggerAnimation(elements, animationName = 'fade-slide-up', delayIncrement = 100) {
    elements.forEach((element, index) => {
        element.style.animation = `${animationName} 0.5s ease-out forwards`;
        element.style.animationDelay = `${index * delayIncrement}ms`;
    });
}

/**
 * Aplica efecto de pulso a un elemento
 * @param {HTMLElement} element - El elemento
 * @param {number} count - Número de pulsaciones
 * @param {number} duration - Duración de cada pulsación (ms)
 */
function pulseElement(element, count = 3, duration = 200) {
    if (!element) return;
    
    let pulseCount = 0;
    const pulse = () => {
        element.style.transform = 'scale(1.05)';
        setTimeout(() => {
            element.style.transform = 'scale(1)';
            pulseCount++;
            if (pulseCount < count) {
                setTimeout(pulse, duration);
            }
        }, duration / 2);
    };
    
    pulse();
}

/**
 * Aplica efecto de shake a un elemento
 * @param {HTMLElement} element - El elemento
 * @param {number} intensity - Intensidad del movimiento
 */
function shakeElement(element, intensity = 10) {
    if (!element) return;
    
    element.style.animation = `shake ${intensity * 0.05}s ease-in-out`;
}

/**
 * Aplica efecto de bounce (rebote) a un elemento
 * @param {HTMLElement} element - El elemento
 */
function bounceElement(element) {
    if (!element) return;
    
    element.style.animation = 'elastic-bounce 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55) forwards';
    
    setTimeout(() => {
        element.style.animation = '';
    }, 600);
}

/**
 * Aplica efecto de flip (volteo) a un elemento
 * @param {HTMLElement} element - El elemento
 */
function flipElement(element) {
    if (!element) return;
    
    element.style.animation = 'flip 0.6s ease-in-out forwards';
    
    setTimeout(() => {
        element.style.animation = '';
    }, 600);
}

/**
 * Anima la transición de un elemento de visible a oculto
 * @param {HTMLElement} element - El elemento
 * @param {boolean} show - true para mostrar, false para ocultar
 * @param {string} animation - Tipo de animación
 */
function toggleAnimatedVisibility(element, show = true, animation = 'fade-slide-up') {
    if (!element) return;
    
    if (show) {
        element.classList.remove('hidden');
        element.style.animation = `${animation} 0.4s ease-out forwards`;
    } else {
        element.style.animation = `zoom-out 0.3s ease-in forwards`;
        setTimeout(() => {
            element.classList.add('hidden');
            element.style.animation = '';
        }, 300);
    }
}

/**
 * Crea un efecto confetti (papel picado) al hacer clic
 * @param {number} count - Número de partículas
 */
function createConfetti(count = 30) {
    for (let i = 0; i < count; i++) {
        const confetti = document.createElement('div');
        confetti.className = 'confetti';
        confetti.style.left = Math.random() * window.innerWidth + 'px';
        confetti.style.top = '-10px';
        confetti.style.backgroundColor = [
            'var(--color-primario)',
            'var(--color-secundario)',
            'var(--color-exito)',
            'var(--color-advertencia)',
            'var(--color-peligro)'
        ][Math.floor(Math.random() * 5)];
        confetti.style.animationDelay = Math.random() * 0.5 + 's';
        confetti.style.transform = `rotate(${Math.random() * 360}deg)`;
        
        document.body.appendChild(confetti);
        
        setTimeout(() => confetti.remove(), 3000);
    }
}

/**
 * Anima un número contador desde un valor a otro
 * @param {HTMLElement} element - El elemento con el número
 * @param {number} endValue - Valor final
 * @param {number} duration - Duración de la animación (ms)
 */
function animateCounter(element, endValue, duration = 1000) {
    if (!element) return;
    
    const startValue = parseInt(element.textContent) || 0;
    const increment = (endValue - startValue) / (duration / 16);
    let currentValue = startValue;
    
    const counter = setInterval(() => {
        currentValue += increment;
        if ((increment > 0 && currentValue >= endValue) || (increment < 0 && currentValue <= endValue)) {
            element.textContent = endValue;
            clearInterval(counter);
        } else {
            element.textContent = Math.floor(currentValue);
        }
    }, 16);
}

/**
 * Aplica efecto de borde animado a un elemento
 * @param {HTMLElement} element - El elemento
 */
function applyAnimatedBorder(element) {
    if (!element) return;
    
    element.classList.add('animated-border');
}

/**
 * Aplica efecto de sombra animada a un elemento
 * @param {HTMLElement} element - El elemento
 */
function applyAnimatedShadow(element) {
    if (!element) return;
    
    element.classList.add('shadow-animate');
}

/**
 * Anima el cambio de altura de un elemento (expand/collapse)
 * @param {HTMLElement} element - El elemento
 * @param {boolean} expand - true para expandir, false para contraer
 */
function animateHeight(element, expand = true) {
    if (!element) return;
    
    if (expand) {
        element.classList.remove('collapse');
        element.classList.add('expand');
    } else {
        element.classList.remove('expand');
        element.classList.add('collapse');
    }
}

/**
 * Aplica efecto de ondulación (wave) a un elemento
 * @param {HTMLElement} element - El elemento
 */
function waveEffect(element) {
    if (!element) return;
    
    element.classList.add('wave');
    
    setTimeout(() => {
        element.classList.remove('wave');
    }, 600);
}

/**
 * Anima la aparición gradual de texto
 * @param {HTMLElement} element - El elemento con el texto
 * @param {number} duration - Duración en milisegundos
 */
function typewriterEffect(element, duration = 2000) {
    if (!element) return;
    
    const text = element.textContent;
    element.textContent = '';
    
    const charsPerMs = text.length / duration;
    let currentIndex = 0;
    
    const typeInterval = setInterval(() => {
        element.textContent += text[currentIndex];
        currentIndex++;
        
        if (currentIndex >= text.length) {
            clearInterval(typeInterval);
        }
    }, 1 / charsPerMs);
}

/**
 * Anima una barra de progreso
 * @param {HTMLElement} progressBar - El elemento de la barra
 * @param {number} endPercentage - Porcentaje final (0-100)
 * @param {number} duration - Duración en milisegundos
 */
function animateProgress(progressBar, endPercentage = 100, duration = 1000) {
    if (!progressBar) return;
    
    const startPercentage = parseInt(progressBar.style.width) || 0;
    const increment = (endPercentage - startPercentage) / (duration / 16);
    let currentPercentage = startPercentage;
    
    const progressInterval = setInterval(() => {
        currentPercentage += increment;
        
        if ((increment > 0 && currentPercentage >= endPercentage) || 
            (increment < 0 && currentPercentage <= endPercentage)) {
            progressBar.style.width = endPercentage + '%';
            clearInterval(progressInterval);
        } else {
            progressBar.style.width = currentPercentage + '%';
        }
    }, 16);
}

/**
 * Aplica animación de gradiente cambiante a un elemento
 * @param {HTMLElement} element - El elemento
 */
function applyGradientAnimation(element) {
    if (!element) return;
    
    element.classList.add('gradient-animated');
}

/**
 * Crea un efecto de línea de progreso
 * @param {HTMLElement} container - El contenedor donde crear la línea
 */
function createProgressLine(container) {
    if (!container) return;
    
    const line = document.createElement('div');
    line.className = 'line-progress';
    container.appendChild(line);
    
    setTimeout(() => {
        line.remove();
    }, 1500);
}

/**
 * Anima múltiples elementos con efecto stagger
 * @param {string} selector - Selector CSS de los elementos
 * @param {string} animationName - Nombre de la animación
 */
function staggerAnimateBySelector(selector, animationName = 'fade-slide-up') {
    const elements = document.querySelectorAll(selector);
    staggerAnimation(elements, animationName, 100);
}

// Exportar funciones si se usa como módulo
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        animateElement,
        staggerAnimation,
        pulseElement,
        shakeElement,
        bounceElement,
        flipElement,
        toggleAnimatedVisibility,
        createConfetti,
        animateCounter,
        applyAnimatedBorder,
        applyAnimatedShadow,
        animateHeight,
        waveEffect,
        typewriterEffect,
        animateProgress,
        applyGradientAnimation,
        createProgressLine,
        staggerAnimateBySelector
    };
}
