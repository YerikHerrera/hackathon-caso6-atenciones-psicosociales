# Requirements — Sistema de Consolidado y Seguimiento de Atenciones Psicosociales
**Proyecto:** Caso 6 · RETO C · Unleashed Junior Hackathon SENA  
**Stack:** Django · SQLite · Bootstrap 5  
**Versión:** 1.0 — Requirements-First Spec

---

## Contexto del sistema

La aplicación permite a profesionales psicosociales del SENA registrar y hacer seguimiento a las atenciones brindadas a aprendices. Un coordinador consolida la información y consulta estadísticas. Toda la información es 100% inventada (datos de prueba), y el historial nunca se elimina.

---

## Reglas globales (aplican a todas las HU)

| ID   | Regla |
|------|-------|
| RG-1 | Ningún registro de atención, seguimiento ni aprendiz puede eliminarse físicamente. `on_delete=PROTECT` en todas las FK hacia esos modelos. |
| RG-2 | Solo se usan datos inventados. El sistema no procesa ni almacena información real de personas. |
| RG-3 | El campo `profesional` de `Atencion` y `Seguimiento` se asigna automáticamente al usuario autenticado en el momento de la creación; no es editable por el usuario. |
| RG-4 | Todo acceso a vistas protegidas requiere sesión activa (`@login_required`). Sin sesión, redirige a `/login/`. |
| RG-5 | Los mensajes de error al usuario se muestran en español y son específicos (no genéricos). |

---

## HU-01 · Registrar atención psicosocial

**Como** profesional psicosocial autenticado,  
**quiero** registrar una nueva atención para un aprendiz,  
**para** dejar constancia de la intervención realizada con fecha, motivo y observaciones.

### Criterios de aceptación

| ID      | Criterio |
|---------|----------|
| HU01-1  | El formulario expone los campos: aprendiz (selección obligatoria), fecha, motivo y observaciones. |
| HU01-2  | Si alguno de los cuatro campos requeridos está vacío, el sistema muestra un mensaje de error en español y no guarda el registro. |
| HU01-3  | Al guardar, el campo `profesional` se asigna automáticamente a `request.user`; el usuario no lo ve ni lo modifica. |
| HU01-4  | El sistema redirige al historial del aprendiz (`detalle_aprendiz`) tras un guardado exitoso. |
| HU01-5  | La atención persiste con `on_delete=PROTECT` tanto en la FK a `Aprendiz` como en la FK a `Usuario` (RG-1). |
| HU01-6  | Un profesional no puede registrar una atención en nombre de otro profesional. |
| HU01-7  | El coordinador también puede registrar atenciones; en ese caso queda como `profesional` del registro. |

### Reglas de negocio

- `fecha` no puede ser futura (mayor a `date.today()`).
- `motivo` tiene un máximo de 200 caracteres.
- `observaciones` es texto libre sin límite de longitud mínima definida, pero no puede guardarse vacío.

### Modelo involucrado

```
Atencion(aprendiz FK, profesional FK, fecha Date, motivo CharField(200),
         observaciones TextField, creado_en auto, actualizado_en auto)
```

---

## HU-02 · Buscar aprendiz y ver historial completo

**Como** usuario autenticado (profesional o coordinador),  
**quiero** buscar un aprendiz por número de documento o nombre,  
**para** acceder a su historial completo de atenciones y seguimientos.

### Criterios de aceptación

| ID      | Criterio |
|---------|----------|
| HU02-1  | La búsqueda acepta fragmentos parciales de documento, nombre o ficha (filtro `icontains` con `Q`). |
| HU02-2  | Si no hay coincidencias, la lista muestra un estado vacío con mensaje informativo. |
| HU02-3  | Desde el resultado de búsqueda se accede a la vista `detalle_aprendiz`. |
| HU02-4  | `detalle_aprendiz` muestra todos los datos del aprendiz, todas sus atenciones ordenadas por fecha descendente, y los seguimientos de cada atención. |
| HU02-5  | Un profesional ve el historial completo del aprendiz (todas las atenciones, independientemente de quién las registró). |
| HU02-6  | La búsqueda está disponible para cualquier usuario autenticado; no requiere rol específico. |

### Reglas de negocio

- El historial es de solo lectura en esta vista; los botones de acción (nueva atención, nuevo seguimiento) están presentes pero sujetos a las reglas de permisos de HU-01 y HU-03.
- El historial nunca muestra registros borrados porque no existe borrado (RG-1).

### Modelo involucrado

```
Aprendiz(documento unique, nombre, ficha, programa, creado_en)
  → atenciones (related_name) → Atencion
      → seguimientos (related_name) → Seguimiento
```

---

## HU-03 · Registrar seguimiento de una atención

**Como** profesional psicosocial autenticado,  
**quiero** agregar un seguimiento a una atención existente,  
**para** documentar la evolución del caso a lo largo del tiempo.

### Criterios de aceptación

| ID      | Criterio |
|---------|----------|
| HU03-1  | El seguimiento se crea siempre asociado a una `Atencion` existente; el campo `atencion` no es seleccionable libremente por el usuario. |
| HU03-2  | Los campos requeridos son: fecha y observaciones. Si alguno está vacío, el sistema devuelve error en español. |
| HU03-3  | El campo `profesional` del seguimiento se asigna automáticamente a `request.user` (RG-3). |
| HU03-4  | Un profesional solo puede agregar seguimientos a atenciones que él mismo registró. |
| HU03-5  | Un coordinador puede agregar seguimientos a cualquier atención. |
| HU03-6  | Si un profesional intenta agregar seguimiento a una atención ajena, recibe un mensaje de error y es redirigido al historial del aprendiz. |
| HU03-7  | El seguimiento persiste con `on_delete=PROTECT` en la FK a `Atencion` (RG-1). |

### Reglas de negocio

- `fecha` no puede ser anterior a la `fecha` de la atención a la que pertenece.
- Un seguimiento no tiene límite de cantidad por atención.

### Modelo involucrado

```
Seguimiento(atencion FK, profesional FK, fecha Date,
            observaciones TextField, creado_en auto)
```

---

## HU-04 · Consultar estadísticas por profesional y periodo

**Como** coordinador autenticado,  
**quiero** ver un dashboard con el consolidado de atenciones por profesional y por periodo,  
**para** hacer seguimiento al trabajo del equipo psicosocial.

### Criterios de aceptación

| ID      | Criterio |
|---------|----------|
| HU04-1  | Solo los usuarios con `rol == 'coordinador'` o `is_superuser` pueden acceder al dashboard. Un profesional que intente acceder recibe un mensaje de advertencia y es redirigido a `home`. |
| HU04-2  | El dashboard muestra: total de aprendices, total de atenciones, total de seguimientos. |
| HU04-3  | El dashboard muestra una tabla con el número de atenciones agrupado por profesional, ordenado de mayor a menor. |
| HU04-4  | (Siguiente iteración) El dashboard permite filtrar por rango de fechas (fecha inicio y fecha fin); por defecto muestra el mes en curso. |
| HU04-5  | El conteo por profesional usa el nombre completo del usuario (`first_name + last_name`) y cae a `username` si no tiene nombre. |

### Reglas de negocio

- Las estadísticas reflejan únicamente atenciones registradas en el sistema; no hay datos proyectados ni calculados externamente.
- El coordinador no puede modificar ningún registro desde el dashboard.

### Vista y query

```python
# Agrupación base implementada
Atencion.objects
  .values('profesional__first_name', 'profesional__last_name', 'profesional__username')
  .annotate(total=Count('id'))
  .order_by('-total')
```

---

## HU-05 · Control de roles y permisos

**Como** administrador del sistema,  
**quiero** que cada rol tenga acceso estrictamente delimitado,  
**para** garantizar la confidencialidad y la integridad de los registros.

### Criterios de aceptación

| ID      | Criterio |
|---------|----------|
| HU05-1  | El modelo `Usuario` extiende `AbstractUser` con el campo `rol` de tipo `CharField` con opciones: `profesional`, `coordinador`, `admin`. |
| HU05-2  | Un profesional solo puede crear y editar sus propios registros de atenciones y seguimientos. |
| HU05-3  | Un profesional puede ver el historial completo de cualquier aprendiz (lectura), pero no puede modificar atenciones ni seguimientos de otro profesional. |
| HU05-4  | Un coordinador puede ver todos los historiales y el dashboard; no puede crear ni modificar atenciones (salvo que el caso de uso lo requiera explícitamente, como en HU-01). |
| HU05-5  | Un administrador (`is_superuser`) tiene acceso total, equivalente al panel de Django Admin. |
| HU05-6  | Cualquier intento de acceso no autorizado a una vista protegida devuelve redirección con mensaje de error en español, nunca un HTTP 403 silencioso. |
| HU05-7  | El rol de un usuario no puede ser modificado por el propio usuario desde la interfaz de la aplicación. |

### Matriz de permisos

| Acción                              | Profesional       | Coordinador | Admin |
|-------------------------------------|-------------------|-------------|-------|
| Login / Logout                      | ✅                 | ✅           | ✅     |
| Buscar aprendiz / ver historial     | ✅                 | ✅           | ✅     |
| Registrar aprendiz                  | ✅                 | ✅           | ✅     |
| Registrar atención (propia)         | ✅                 | ✅           | ✅     |
| Editar atención ajena               | ❌                 | ❌           | ✅     |
| Registrar seguimiento (atención propia) | ✅             | ✅           | ✅     |
| Registrar seguimiento (atención ajena) | ❌              | ✅           | ✅     |
| Ver dashboard de estadísticas       | ❌                 | ✅           | ✅     |
| Panel Django Admin                  | ❌                 | ❌           | ✅     |
| Eliminar cualquier registro         | ❌                 | ❌           | ❌     |

### Reglas de negocio

- El control de permisos se implementa en la capa de vistas (`views.py`) mediante comprobaciones de `request.user.rol`.
- No se usa `django.contrib.auth` Permissions/Groups en el MVP; el campo `rol` del modelo `Usuario` es la fuente de verdad.
- Si se agrega en el futuro el rol `admin` como no-superuser, debe heredar las mismas restricciones que `coordinador` más el acceso al panel de administración.

---

## Dependencias entre historias

```
HU-05 (roles/auth)
  └─ HU-01 (registrar atención)
       └─ HU-03 (registrar seguimiento)
  └─ HU-02 (buscar + historial)
  └─ HU-04 (estadísticas)
```

HU-05 es el cimiento: sin autenticación y roles funcionales, ninguna otra HU puede validarse.

---

## Fuera de alcance (RETO C — MVP)

Los siguientes ítems están identificados pero **no forman parte de este spec**:

- Función de IA para resumir observaciones (fase 2).
- Gráficos interactivos en el dashboard (fase 2).
- Filtrado por rango de fechas en el dashboard (HU04-4, marcada como siguiente iteración).
- Exportación a Excel/PDF.
- Notificaciones o alertas automáticas.
- API REST.

---

*Generado con Kiro · Spec psicosocial v1.0*
