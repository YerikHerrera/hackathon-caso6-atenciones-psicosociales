# Checklist de Verificación — Demo · Caso 6 · RETO C
**Unleashed Junior Hackathon SENA · CGMLTI**  
Basado en: Matriz ISO/IEC/IEEE 29119-3 (CP-001 – CP-017) · Código revisado al 11/12/2026

**Convenciones:**
- ✅ Implementado y verificado en código — solo confirmar visualmente en la demo.
- ☑ Requiere ejecución manual para validar el resultado en pantalla.
- ⬜ Sin implementación actual — anotar resultado durante la demo.

---

## Flujo Profesional

> Usuario: `profesional1` / `123456`  
> Aprendiz de referencia: **María Fernanda López** · doc. `1001234567`

| # | Caso | Criterio | Estado |
|---|------|----------|--------|
| CP-001 | Login con `profesional1` | Redirige a home y muestra nombre + rol "Profesional Psicosocial" en la navbar | ✅ |
| CP-004 | Buscar aprendiz por **documento** `1001234567` | Aparece en la lista; al hacer clic muestra historial completo | ✅ |
| CP-005 | Buscar aprendiz por **nombre parcial** `María` | Lista incluye al menos a María Fernanda López | ✅ |
| CP-021 | Búsqueda sin resultados (`9999999999`) | Muestra estado vacío con mensaje — **no** pantalla en blanco | ✅ |
| CP-004 | Ver historial completo | Atenciones en orden descendente, con fecha, motivo, profesional y seguimientos anidados | ✅ |
| CP-020 | Contador de atenciones/seguimientos | Encabezado del historial muestra `N atención(es) · M seguimiento(s)` | ✅ |
| CP-001 | Registrar atención — datos válidos | Formulario acepta aprendiz + fecha hoy + motivo + observaciones; guarda y redirige al historial | ✅ |
| CP-001 | Fecha futura en atención rechazada | Ingresar fecha de mañana → mensaje de error en español, no guarda | ✅ |
| CP-002 | Campos obligatorios vacíos rechazados | Enviar formulario sin motivo → mensaje específico, no guarda | ✅ |
| CP-003 | Autoría automática del profesional | La atención guardada muestra `profesional1` sin que haya sido seleccionado manualmente | ✅ |
| CP-007 | Registrar seguimiento en atención **propia** | Desde historial, pulsar "+ Seguimiento" en atención de `profesional1` → guarda correctamente | ✅ |
| CP-008 | Seguimiento sin atención de referencia | No existe URL ni botón para crear seguimiento sin `atencion_id` en la URL | ✅ |
| CP-007 | Fecha de seguimiento futura rechazada | Ingresar fecha de mañana → mensaje de error | ✅ |
| CP-007 | Fecha de seguimiento anterior a la atención rechazada | Ingresar fecha anterior a la atención → mensaje con la fecha mínima permitida | ✅ |
| CP-009 | Seguimientos en orden cronológico con autoría | Seguimientos aparecen de menor a mayor fecha, cada uno con nombre del profesional | ✅ |
| CP-012 | Intentar acceder a `/dashboard/` | Redirige a home con mensaje de advertencia | ✅ |
| CP-012 | Botón "Dashboard" no visible en navbar | La navbar de `profesional1` no muestra el enlace al dashboard | ✅ |
| CP-012 | Intentar agregar seguimiento a atención de `profesional2` | Botón "+Seguimiento" muestra candado "Sin permiso"; si accede por URL → redirige con error | ✅ |
| CP-014 | Resumir caso con IA | Pulsar "Resumir caso con IA" → aparece callout azul con resumen en 5 oraciones | ✅ |
| CP-014 | Badge de modo IA | Sin API key → badge amarillo "Modo local — sin API"; con Groq → badge azul "IA activa" | ✅ |
| CP-014 | Spinner durante generación | El botón muestra spinner y se deshabilita mientras carga | ✅ |

---

## Flujo Coordinador

> Usuario: `coordinador1` / `123456`

| # | Caso | Criterio | Estado |
|---|------|----------|--------|
| — | Login con `coordinador1` | Redirige a home y muestra rol "Coordinador" en la navbar | ✅ |
| CP-010 | Acceder al dashboard | Enlace visible en navbar; carga sin redirección | ✅ |
| CP-010 | Totales globales en el dashboard | Muestra total de aprendices, atenciones y seguimientos en 3 tarjetas | ✅ |
| CP-010 | Tabla de atenciones por profesional | Lista `profesional1` y `profesional2` con sus conteos correctos | ☑ |
| CP-010 | Filtrar por periodo — mes actual (default) | Al abrir el dashboard sin parámetros: badge "Mes actual", tabla muestra atenciones del mes | ✅ |
| CP-010 | Filtrar por periodo — rango personalizado | Ingresar fechas válidas → badge "Personalizado", tabla actualiza conteos | ✅ |
| CP-010 | Filtro con `fecha_inicio > fecha_fin` | Muestra mensaje de advertencia y resetea al mes actual | ✅ |
| CP-010 | Filtro sin resultados en el periodo | Tabla muestra "Sin atenciones en el periodo seleccionado." | ✅ |
| CP-010 | Botón "Limpiar" en el dashboard | Elimina los parámetros de la URL y vuelve al mes actual | ✅ |
| CP-022 | Ver historial de cualquier aprendiz | Puede acceder al historial de aprendices atendidos por `profesional2` | ✅ |
| CP-012 | No puede editar atenciones de `profesional1` | Botón "+Seguimiento" visible en atenciones ajenas (coordinador puede agregar seguimientos); no existe botón "Editar" ni "Eliminar" | ✅ |
| CP-015 | Consultar antecedentes consolidados | Historial muestra todas las atenciones y seguimientos con autoría de cada uno | ✅ |
| CP-014 | Resumir caso con IA desde la vista de coordinador | El resumen funciona igual; muestra badge de modo correcto | ✅ |

---

## Validaciones de negocio

| # | Caso | Criterio | Estado |
|---|------|----------|--------|
| CP-002 | Atención — aprendiz no seleccionado | Error "Todos los campos son obligatorios", no guarda | ✅ |
| CP-002 | Atención — motivo vacío | Error "Todos los campos son obligatorios", no guarda | ✅ |
| CP-002 | Atención — observaciones vacías | Error "Todos los campos son obligatorios", no guarda | ✅ |
| CP-002 | Atención — fecha vacía | Error "Todos los campos son obligatorios", no guarda | ✅ |
| CP-001 | Fecha de atención futura rechazada (backend) | Manipular el `max=` del `<input>` y enviar igualmente → la vista rechaza con mensaje | ✅ |
| CP-007 | Fecha de seguimiento futura rechazada (backend) | Mismo mecanismo — vista rechaza | ✅ |
| CP-007 | Fecha de seguimiento < fecha atención padre | Mensaje con fecha mínima en formato `dd/mm/AAAA` | ✅ |
| CP-003 | Campo profesional no aparece en el formulario | No existe `<select>` ni `<input>` de profesional en el formulario de atención | ✅ |
| CP-006 | Historial no eliminable | No existe botón "Eliminar" ni "Borrar" para atenciones, seguimientos ni aprendices | ✅ |
| CP-006 | `on_delete=PROTECT` en modelos | Intentar borrar desde Django Admin → error de integridad referencial | ✅ |
| CP-013 | Tres roles existen y son distintos | Panel Admin muestra `profesional`, `coordinador`, `admin` como opciones del campo `rol` | ✅ |
| CP-021 | Búsqueda sin resultados — estado informativo | Muestra icono + mensaje + enlace "Ver todos los aprendices"; no página en blanco | ✅ |

---

## Verificaciones de roles y permisos

| # | Caso | Criterio | Estado |
|---|------|----------|--------|
| CP-011 | `profesional1` no ve dashboard en navbar | El enlace "Dashboard" no aparece para rol profesional | ✅ |
| CP-011 | `profesional1` accede a `/dashboard/` por URL directa | Redirige a home con `messages.warning` en español | ✅ |
| CP-012 | `profesional1` intenta seguimiento en atención de `profesional2` | Badge candado en el botón; URL directa redirige con error | ✅ |
| CP-013 | `coordinador1` ve todas las atenciones en `/atenciones/` | Título "Todas las atenciones", lista incluye registros de ambos profesionales | ✅ |
| CP-022 | `coordinador1` puede agregar seguimiento a atención ajena | Botón "+Seguimiento" visible y funcional en atenciones de `profesional1` | ✅ |
| CP-013 | Navbar muestra nombre completo + rol | `Ana Martínez (Profesional Psicosocial)` / `Laura Gómez (Coordinador)` | ✅ |
| CP-013 | Ítem activo resaltado en navbar | La sección actual tiene subrayado y `font-weight: 600` | ✅ |

---

## Resumen de cobertura

| Bloque | Total ítems | ✅ Verificado en código | ☑ Solo verificación visual |
|--------|------------|----------------------|--------------------------|
| Flujo Profesional | 21 | 21 | 0 |
| Flujo Coordinador | 13 | 12 | 1 |
| Validaciones de negocio | 12 | 12 | 0 |
| Roles y permisos | 7 | 7 | 0 |
| **Total** | **53** | **52** | **1** |

El único ítem marcado ☑ (tabla de conteos en el dashboard) requiere que los datos de prueba estén cargados y los conteos en pantalla coincidan con la BD — no es un gap de código sino una comprobación de datos en vivo.

---

## Datos de referencia para la demo

```
Usuarios de prueba
  profesional1 / 123456  → Ana Martínez
  profesional2 / 123456  → Carlos Ramírez
  coordinador1 / 123456  → Laura Gómez

Aprendices con historial cargado (cargar_datos)
  1001234567  María Fernanda López    — 2 atenciones, 1 seguimiento (profesional1)
  1002345678  Juan Camilo Pérez       — 1 atención (profesional1)
  1003456789  Sofía Andrea Morales    — 1 atención (profesional2)
  1005678901  Valentina Castro        — 1 atención (profesional2)

Búsqueda sin resultados (caso negativo)
  Documento:  9999999999
  Nombre:     NombreQueNoExiste XYZ
```

**Orden de ejecución sugerido para la demo (8 minutos):**

1. Login `profesional1` → home con contadores (30 s)
2. Buscar `1001234567` → historial → contador de atenciones/seguimientos (45 s)
3. Registrar nueva atención → fecha válida → confirmar autoría automática (60 s)
4. Intentar fecha futura → ver error en español (20 s)
5. Registrar seguimiento → intentar fecha anterior a atención → ver error (45 s)
6. Pulsar "Resumir caso con IA" → mostrar callout con badge (30 s)
7. Intentar `/dashboard/` como profesional → ver redirección (15 s)
8. Login `coordinador1` → dashboard → filtrar por periodo → badge "Personalizado" (60 s)
9. Ver historial de aprendiz de `profesional2` como coordinador (30 s)
10. Buscar término inexistente → mostrar estado vacío informativo (20 s)

---

*Generado con Kiro · Checklist demo v1.0 · 11/12/2026*
