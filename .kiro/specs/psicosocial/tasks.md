# Tasks — Sistema de Consolidado y Seguimiento de Atenciones Psicosociales
**Proyecto:** Caso 6 · RETO C · Unleashed Junior Hackathon SENA  
**Basado en:** requirements.md v1.0 · design.md v1.0  
**Prioridad:** MVP primero, IA después, demo al final

---

## Estado del código base

Las tareas marcadas ✅ ya están implementadas y validadas.  
Las tareas sin marcar son el trabajo pendiente.

---

## Bloque 1 — Base funcional (ya implementada ✅)

- [x] 1.1 Modelo `Usuario` con campo `rol` (profesional / coordinador / admin)
- [x] 1.2 Modelos `Aprendiz`, `Atencion`, `Seguimiento` con `on_delete=PROTECT`
- [x] 1.3 Login / logout con `django.contrib.auth`
- [x] 1.4 Vista `crear_atencion` — campos obligatorios + autoría automática
- [x] 1.5 Vista `lista_aprendices` — búsqueda por documento, nombre y ficha
- [x] 1.6 Vista `detalle_aprendiz` — historial completo con seguimientos anidados
- [x] 1.7 Vista `crear_seguimiento` — asociado a atención existente
- [x] 1.8 Vista `mis_atenciones` — profesional ve las suyas, coordinador ve todas
- [x] 1.9 Vista `dashboard` — totales y tabla por profesional
- [x] 1.10 Comando `cargar_datos` — datos 100% inventados precargados
- [x] 1.11 Helpers `_es_coordinador_o_admin` y `_puede_escribir_sobre_atencion`
- [x] 1.12 Validación: fecha de atención no puede ser futura
- [x] 1.13 Validación: fecha de seguimiento no puede ser futura
- [x] 1.14 Validación: fecha de seguimiento ≥ fecha de atención padre
- [x] 1.15 Template `detalle_aprendiz.html` — botón "+ Seguimiento" oculto para registros ajenos

---

## Bloque 2 — Dashboard con filtro de periodo (HU-04)

> **Estimado:** 45 minutos · Archivos: `views.py`, `dashboard.html`

- [x] 2.1 **`views.py:dashboard`** — leer `fecha_inicio` y `fecha_fin` del GET  
  - Default: primer día del mes actual hasta hoy  
  - Validar que `fecha_inicio ≤ fecha_fin`; si no, mensaje warning y usar default  
  - Aplicar `Atencion.objects.filter(fecha__range=(fecha_inicio, fecha_fin))` al query de agrupación  
  - Pasar `fecha_inicio`, `fecha_fin`, `hoy` y `filtro_activo` al contexto del template  

- [x] 2.2 **`dashboard.html`** — formulario GET de filtro por periodo  
  - Dos `<input type="date">` con `name="fecha_inicio"` / `name="fecha_fin"`  
  - Atributo `max="{{ hoy }}"` en ambos campos  
  - Botón "Filtrar" (submit) y botón "Limpiar" (enlace a `/dashboard/` sin params)  
  - Subtítulo en la tabla: `"Periodo: {{ fecha_inicio }} – {{ fecha_fin }}"`  

- [x] 2.3 **`dashboard.html`** — indicador visual del periodo activo  
  - Badge `"Mes actual"` cuando no hay parámetros de filtro  
  - Badge `"Personalizado"` cuando hay parámetros activos  

---

## Bloque 3 — Función de IA: resumir observaciones (HU-06)

> **Estimado:** 60–90 minutos · Archivos nuevos: `ia_service.py`; modificados: `views.py`, `urls.py`, `detalle_aprendiz.html`, `settings.py`

- [x] 3.1 **`atenciones/ia_service.py`** — módulo con interfaz `resumir(texto) -> str`  
  - Clase `IANoDisponibleError(Exception)`  
  - Estrategia 1 (Groq): si `IA_PROVIDER == 'groq'` y `IA_API_KEY` → llama3-8b-8192  
  - Estrategia 2 (endpoint propio): si `IA_API_URL` + `IA_API_KEY` configurados  
  - Estrategia 3 (fallback local): extrae primeras 5 oraciones relevantes, sin red  
  - Prompt base en constante `PROMPT_SISTEMA`  

- [x] 3.2 **`settings.py`** — variables `IA_PROVIDER`, `IA_API_URL`, `IA_API_KEY`, `IA_TIMEOUT` al final  

- [x] 3.3 **`views.py`** — vista `resumir_caso(request, pk)` con `@login_required`  
  - Recopila observaciones en orden cronológico (atenciones + seguimientos)  
  - Sin texto → `messages.info` + redirect  
  - Flag `resumen_es_fallback` al contexto para distinguir modo en el template  

- [x] 3.4 **`urls.py`** — ruta `aprendices/<int:pk>/resumir/` registrada  

- [x] 3.5 **`detalle_aprendiz.html`** — botón con spinner JS + callout Bootstrap con badge de modo  

---

## Bloque 4 — Pulido de UI y experiencia de demo

> **Estimado:** 30 minutos · Archivos: templates varios

- [x] 4.1 **`lista_aprendices.html`** — estado vacío explícito cuando no hay resultados  
  - Icono + mensaje `"No se encontraron aprendices con '<strong>{{ q }}</strong>'."`  
  - Botón "Limpiar" en el input group y enlace "Ver todos los aprendices" en el empty state  

- [x] 4.2 **`base.html`** — ítem activo en la barra de navegación  
  - Clase `active` vía `request.resolver_match.url_name`; cubre rutas agrupadas  
  - Etiqueta del ítem "Mis/Todas las Atenciones" cambia según rol  

- [x] 4.3 **`home.html`** — card de acceso rápido al dashboard solo para coordinador/admin  
  - Cuarto card con icono, descripción y enlace al dashboard  
  - Solo visible para `coordinador`, `admin` o `is_superuser`  

- [x] 4.4 **`detalle_aprendiz.html`** + **`views.py`** — contador en el encabezado  
  - `N atención(es) · M seguimiento(s)` bajo el nombre del aprendiz  
  - `total_seguimientos` calculado en `detalle_aprendiz` y pasado al contexto  

---

## Bloque 5 — Verificación final antes de la demo

> **Estimado:** 20 minutos

- [x] 5.1 Ejecutar `python manage.py check` — cero errores ✓  
- [ ] 5.2 Ejecutar `python manage.py migrate --check` — sin migraciones pendientes  
- [ ] 5.3 Recorrer el flujo completo con `profesional1`: registrar atención → seguimiento → ver historial  
- [ ] 5.4 Recorrer el flujo con `coordinador1`: dashboard con filtro → ver historial de cualquier aprendiz → resumir caso  
- [ ] 5.5 Verificar que `profesional1` no puede agregar seguimiento a atención de `profesional2`  
- [ ] 5.6 Verificar que `profesional1` no puede acceder a `/dashboard/`  
- [ ] 5.7 Verificar que la función de IA muestra resultado (o fallback legible) sin API key configurada  
- [ ] 5.8 Verificar que `python manage.py cargar_datos` es idempotente (se puede ejecutar dos veces sin duplicados)  

---

## Orden de ejecución recomendado

```
Bloque 2 (filtro dashboard)   → 45 min
  ↓
Bloque 3 (IA)                 → 60–90 min
  ↓
Bloque 4 (UI pulido)          → 30 min
  ↓
Bloque 5 (verificación demo)  → 20 min
```

**Total estimado de trabajo pendiente: ~2.5–3 horas**

---

## Archivos por tarea

| Tarea | Archivo(s) |
|-------|-----------|
| 2.1 | `atenciones/views.py` |
| 2.2, 2.3 | `templates/atenciones/dashboard.html` |
| 3.1 | `atenciones/ia_service.py` *(nuevo)* |
| 3.2 | `hackathon_caso6/settings.py` |
| 3.3 | `atenciones/views.py` |
| 3.4 | `atenciones/urls.py` |
| 3.5 | `templates/atenciones/detalle_aprendiz.html` |
| 4.1 | `templates/atenciones/lista_aprendices.html` |
| 4.2 | `templates/base.html` |
| 4.3 | `templates/atenciones/home.html` |
| 4.4 | `templates/atenciones/detalle_aprendiz.html` + `views.py` |
| 5.x | Verificación manual |

---

*Generado con Kiro · Tasks psicosocial v1.0*
