// =========================================================================
//  SERVICIO DE LOADER
// =========================================================================
// Gestión centralizada del loader

let loaderState = {
    isShowing: false,
    isHiding: false,
};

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

    loaderState.isShowing = true;
    loaderState.isHiding = false;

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
    
    // Force reflow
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

    // Si ya se está ocultando, no hacer nada
    if (loaderState.isHiding) {
        return;
    }

    loaderState.isHiding = true;

    // Fade out
    loader.style.opacity = '0';
    loader.style.pointerEvents = 'none';
    loader.style.transition = 'opacity 0.3s ease';

    setTimeout(() => {
        loader.classList.add('hidden');
        loader.style.display = 'none';
        loader.style.visibility = 'hidden';
        
        setTimeout(() => {
            loader.style.transition = '';
            loader.style.opacity = '';
            loader.style.visibility = '';
            loaderState.isShowing = false;
            loaderState.isHiding = false;
        }, 50);
    }, 300);
}
