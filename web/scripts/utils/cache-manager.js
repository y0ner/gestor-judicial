// =========================================================================
//  UTILIDADES - CACHE MANAGER
// =========================================================================
// Gestión de localStorage para caché local

const CACHE_PREFIX = 'GESTOR_JUDICIAL_';
const DEFAULT_TTL = 30 * 60 * 1000; // 30 minutos

function getCacheKey(key) {
    return CACHE_PREFIX + key;
}

function getFromCache(key) {
    const item = localStorage.getItem(getCacheKey(key));
    if (!item) return null;
    
    try {
        const { value, expiration } = JSON.parse(item);
        if (expiration && new Date().getTime() > expiration) {
            localStorage.removeItem(getCacheKey(key));
            return null;
        }
        return value;
    } catch (e) {
        console.error('Error al leer caché:', e);
        return null;
    }
}

function setCache(key, value, ttl = DEFAULT_TTL) {
    try {
        const expiration = new Date().getTime() + ttl;
        localStorage.setItem(getCacheKey(key), JSON.stringify({ value, expiration }));
    } catch (e) {
        console.error('Error al guardar caché:', e);
    }
}

function clearCache(key = null) {
    try {
        if (key === null) {
            Object.keys(localStorage).forEach(k => {
                if (k.startsWith(CACHE_PREFIX)) {
                    localStorage.removeItem(k);
                }
            });
        } else {
            localStorage.removeItem(getCacheKey(key));
        }
    } catch (e) {
        console.error('Error al limpiar caché:', e);
    }
}

function getCacheStats() {
    const keys = Object.keys(localStorage).filter(k => k.startsWith(CACHE_PREFIX));
    const stats = {
        total: keys.length,
        items: []
    };
    
    keys.forEach(key => {
        try {
            const item = JSON.parse(localStorage.getItem(key));
            stats.items.push({
                key: key.replace(CACHE_PREFIX, ''),
                expiresAt: new Date(item.expiration),
                expired: new Date().getTime() > item.expiration
            });
        } catch (e) {
            // Ignorar errores
        }
    });
    
    return stats;
}

function clearExpiredCache() {
    const stats = getCacheStats();
    let cleared = 0;
    
    stats.items.forEach(item => {
        if (item.expired) {
            localStorage.removeItem(getCacheKey(item.key));
            cleared++;
        }
    });
    
    return cleared;
}
