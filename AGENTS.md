# Manual operativo para agentes de IA · Gestor Judicial

Rige cómo trabajan los agentes de IA en este repositorio. Si algo de este archivo choca con
una instrucción de un brief, gana este archivo.

## 1. Qué es este proyecto

App de escritorio para Windows (también corre en Linux) hecha en Python con
[Eel](https://github.com/python-eel/Eel): la interfaz es HTML/CSS/JS en `web/` y el backend
es Python (`app.py`, `backend/`, `autos/`). Gestiona procesos judiciales, llamadas, tareas y
cruza los radicados de los PDF de estados con los procesos activos.

Este repositorio es una **demostración pública con datos ficticios**.

- `backend/storage/`: capa de almacenamiento. Contrato en `base.py`; SQLite local por
  defecto y Supabase si hay `.env`. Vocabulario de hojas y columnas en `hojas.py`.
- `backend/services/`: traduce entre la interfaz (respuestas `{success, data, message}`,
  columnas "No.", "CAJA"...) y el almacenamiento. **La API de Eel de `app.py` no cambia.**
- `tests/contrato_almacen.py`: pruebas que toda implementación de almacenamiento debe pasar.

## 2. Roles

| Rol | Quién | Qué hace |
|---|---|---|
| **Humano** | Yoner | Decide, aprueba cada PR que va a `main` y prueba la app en su PC. |
| **Agente jefe** | Claude Code | Escribe los briefs, crea ramas y *worktrees*, revisa, corre pruebas, abre los PR y fusiona a `dev` con autorización. |
| **Agentes trabajadores** | Gemini (CLI `agy`) | Implementan **una tarea por rama**, en su propio *worktree*, tocando solo los archivos de su brief. |

## 3. Reglas para los trabajadores

1. **Aislamiento:** solo los "Archivos permitidos" del brief. Si hace falta otro, detente y repórtalo.
2. **Sin merge, push, rebase ni cambio de rama.** Commits pequeños en tu rama.
3. **Puedes correr** `.venv/bin/python -m pytest <un archivo de prueba>` y
   `.venv/bin/python -m py_compile <archivo>`. **No** corras la app, ni PyInstaller, ni Docker.
4. **Sin dependencias nuevas** (no hay red). Las disponibles están en `requirements*.txt`.
5. **Código completo:** sin `TODO`/`FIXME`, métodos vacíos ni errores silenciados
   (`except: pass` está prohibido; si un error se ignora a propósito, se registra con `print`).
6. **Pruebas:** toda lógica nueva llega con su prueba en `tests/`. No debilites pruebas
   existentes para que pasen; si una prueba del jefe te parece mal, repórtalo.
7. **Idioma:** español en comentarios, textos de usuario, nombres nuevos y commits.
8. **Estilo:** sigue el estilo del archivo que tocas. No reformatees archivos enteros.

### Prohibido en este repositorio (es público)

- Datos reales: nombres de personas, radicados, juzgados o ciudades reales, teléfonos, correos.
  Los datos de ejemplo salen de `backend/storage/semilla_demo.json` o son claramente ficticios
  (los radicados de ejemplo empiezan por `99999`, un código de municipio que no existe).
- Claves, tokens, URLs de proyectos reales de Supabase, archivos de cuenta de servicio de Google, `.env`.
- Archivos binarios generados (`*.db`, `chromedriver*`, `build/`, `dist/`).
- La clave `service_role` de Supabase en cualquier parte de la app.

## 4. Lista de revisión de cada PR (jefe)

1. **[Aislamiento]** Solo cambió los archivos permitidos.
2. **[Integridad]** Sin `TODO`, simulaciones en producción ni errores silenciados.
3. **[Pruebas]** `.venv/bin/python -m pytest` en verde (todas).
4. **[Datos]** La revisión de datos sensibles previa al push sale vacía.
5. **[Criterios]** Cada criterio de aceptación del brief se puede señalar en el diff.
6. **[Entorno real]** El PR dice qué debe probar el humano.
