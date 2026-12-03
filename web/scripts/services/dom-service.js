// =========================================================================
//  SERVICIO DE DOM
// =========================================================================
// Utilidades generales para manipulación del DOM

function getElementById(id) {
    return document.getElementById(id);
}

function querySelector(selector) {
    return document.querySelector(selector);
}

function querySelectorAll(selector) {
    return document.querySelectorAll(selector);
}

function addClass(element, className) {
    if (element) element.classList.add(className);
}

function removeClass(element, className) {
    if (element) element.classList.remove(className);
}

function toggleClass(element, className) {
    if (element) element.classList.toggle(className);
}

function hasClass(element, className) {
    return element ? element.classList.contains(className) : false;
}

function setText(element, text) {
    if (element) element.textContent = text;
}

function setHTML(element, html) {
    if (element) element.innerHTML = html;
}

function getValue(element) {
    return element ? element.value : '';
}

function setValue(element, value) {
    if (element) element.value = value;
}

function show(element) {
    if (element) element.style.display = '';
}

function hide(element) {
    if (element) element.style.display = 'none';
}

function isVisible(element) {
    return element ? element.style.display !== 'none' : false;
}

function getAttr(element, attr) {
    return element ? element.getAttribute(attr) : '';
}

function setAttr(element, attr, value) {
    if (element) element.setAttribute(attr, value);
}

function removeAttr(element, attr) {
    if (element) element.removeAttribute(attr);
}

function addEventListener(selector, event, callback) {
    const element = typeof selector === 'string' ? document.querySelector(selector) : selector;
    if (element) element.addEventListener(event, callback);
}

function removeEventListener(selector, event, callback) {
    const element = typeof selector === 'string' ? document.querySelector(selector) : selector;
    if (element) element.removeEventListener(event, callback);
}
