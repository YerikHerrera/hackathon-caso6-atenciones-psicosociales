# Design — Sistema de Consolidado y Seguimiento de Atenciones Psicosociales
**Proyecto:** Caso 6 · RETO C · Unleashed Junior Hackathon SENA  
**Stack:** Django 6 · SQLite · Bootstrap 5.3  
**Versión:** 1.0 — basado en requirements.md v1.0 y código actualizado

---

## 1. Arquitectura general

```
┌─────────────────────────────────────────────────────┐
│                    Navegador                        │
│           Bootstrap 5.3 + Bootstrap Icons           │
└───────────────────┬─────────────────────────────────┘
                    │ HTTP (forms, GET params)
┌───────────────────▼─────────────────────────────────┐
│               Django 6 (MVT)                        │
│                                                     │
│  urls.py ──► views.py ──► models.py ──► SQLite      │
│                  │                                  │
│              templates/                             │
│           (herencia base.html)                      │
│                  │                                  │
│          ia_service.py  (nuevo)                     │
│      llama.cpp / API externa HTTP                   │
└─────────────────────────────────────────────────────┘
```

**Decisiones de arquitectura:**

| Decisión | Alternativa descartada | Razón |
|----------|----------------------|-------|
| MVT clásico (sin DRF) | Django REST Framework | Tiempo del hackathon; el frontend ya funciona con templates |
| SQLite | PostgreSQL | Sin infraestructura externa; datos de prueba, no producción |
| `ia_service.py` desacoplado | IA inline en la vista | Permite cambiar el backend de IA sin tocar `views.py` |
| `requests` para llamada a IA | `langchain`, `openai` SDK | Dependencia mínima; funciona con cualquier endpoint compatible |
| Filtros de fecha en la vista | Base de datos stored procedures | Lógica simple, testeable directamente en Python |

---

## 2. Modelos de datos

Los modelos existentes no requieren cambios de esquema. Se documenta el estado final con todas las restricciones de negocio que aplican.

### 2.1 `Usuario` (extiende `AbstractUser`)

```python
rol: CharField(choices=['profesional', 'coordinador', 'admin'], default='profesional')
```

- Fuente de verdad para todos los controles de acceso.
- No se usa `django.contrib.auth` Groups/Permissions en el MVP.

### 2.2 `Aprendiz`

```
documento  CharField(20, unique)   # clave de negocio
nombre     CharField(150)
ficha      CharField(20, blank)
programa   CharField(100, blank)
creado_en  DateTimeField(auto_now_add)
```

Restricción: `on_delete=PROTECT` en todas las FK que apuntan a este modelo.

### 2.3 `Atencion`

```
aprendiz       FK → Aprendiz   (PROTECT)
profesional    FK → Usuario    (PROTECT)
fecha          DateField                    ← validado ≤ hoy en vista
motivo         CharField(200)
observaciones  TextField
creado_en      DateTimeField(auto_now_add)
actualizado_en DateTimeField(auto_now)
```

Ordering: `['-fecha', '-creado_en']`

### 2.4 `Seguimiento`

```
atencion     FK → Atencion  (PROTECT)
profesional  FK → Usuario   (PROTECT)
fecha        DateField                      ← validado: ≥ atencion.fecha y ≤ hoy
observaciones TextField
creado_en    DateTimeField(auto_now_add)
```

Ordering: `['fecha', 'creado_en']`

### Diagrama de relaciones

```
Usuario ──────────────────────────────────────────────┐
   │ (profesional_id)                                 │
   │                                              Seguimiento
   │                                                  │
Aprendiz ──► Atencion ───────────────────────────────►┘
              (aprendiz_id)      (atencion_id)
```

---

## 3. Vistas y URLs

### 3.1 Inventario completo de URLs

| Método | URL | Vista | Rol mínimo |
|--------|-----|-------|-----------|
| GET/POST | `/login/` | `login_view` | Público |
| POST | `/logout/` | `LogoutView` | Autenticado |
| GET | `/` | `home` | Autenticado |
| GET | `/aprendices/` | `lista_aprendices` | Autenticado |
| GET/POST | `/aprendices/nuevo/` | `crear_aprendiz` | Autenticado |
| GET | `/aprendices/<pk>/` | `detalle_aprendiz` | Autenticado |
| GET/POST | `/atenciones/nueva/` | `crear_atencion` | Autenticado |
| GET/POST | `/atenciones/nueva/<aprendiz_id>/` | `crear_atencion` | Autenticado |
| GET | `/atenciones/` | `mis_atenciones` | Autenticado |
| GET/POST | `/seguimiento/<atencion_id>/` | `crear_seguimiento` | Autenticado |
| GET | `/dashboard/` | `dashboard` | Coordinador / Admin |
| GET | `/aprendices/<pk>/resumir/` | `resumir_caso` | Autenticado *(nuevo)* |

### 3.2 Helpers de permisos (ya implementados)

```python
def _es_coordinador_o_admin(user) -> bool
def _puede_escribir_sobre_atencion(user, atencion) -> bool
```

Toda verificación de rol pasa por estos dos helpers. Ninguna vista comprueba `user.rol` directamente.

### 3.3 Flujo de la vista `dashboard` (ampliado con filtro de periodo)

```
GET /dashboard/?fecha_inicio=YYYY-MM-DD&fecha_fin=YYYY-MM-DD
           │
           ▼
   _es_coordinador_o_admin?
      No → redirect('home') + mensaje
      Sí ↓
   Parsear fecha_inicio / fecha_fin
     sin parámetros → mes en curso (1ro del mes a hoy)
     parámetros inválidos → mensaje warning, usar mes en curso
           │
           ▼
   Atencion.objects.filter(fecha__range=(inicio, fin))
     .values('profesional__...')
     .annotate(total=Count('id'))
     .order_by('-total')
           │
           ▼
   Totales globales (sin filtro de periodo)
     total_aprendices, total_atenciones, total_seguimientos
           │
           ▼
   render dashboard.html con:
     por_profesional, totales, fecha_inicio, fecha_fin
```

**Regla de defaults:**
```python
from datetime import date
hoy = date.today()
fecha_inicio_default = hoy.replace(day=1)   # 1ro del mes actual
fecha_fin_default    = hoy
```

**Validación de rango:**
- Si `fecha_inicio > fecha_fin`: mensaje de error, se usa el default del mes en curso.
- Si cualquiera de las dos es futura: se acepta `fecha_fin` hasta hoy como tope silencioso (sin error).

### 3.4 Flujo de la vista `resumir_caso` *(nueva)*

```
GET /aprendices/<pk>/resumir/
           │
           ▼
   Cargar Aprendiz o 404
           │
           ▼
   Recolectar todas las observaciones:
     - Atencion.observaciones  (ordenadas por fecha asc)
     - Seguimiento.observaciones (ordenadas por fecha asc)
           │
           ▼
   ¿Hay texto para resumir?
      No → mensaje info "Sin atenciones registradas", redirect detalle
      Sí ↓
           │
           ▼
   ia_service.resumir(texto_concatenado) → resumen: str
           │
     IA disponible?         IA no disponible / timeout
           │                        │
           ▼                        ▼
   Render detalle_aprendiz   mensaje warning
   con resumen en contexto   "Resumen no disponible"
                             render igual sin resumen
```

---

## 4. Módulo de IA (`atenciones/ia_service.py`)

### 4.1 Responsabilidad

Encapsula toda la interacción con el modelo de lenguaje. `views.py` solo importa `resumir(texto)` y nunca conoce el backend subyacente.

### 4.2 Interfaz pública

```python
def resumir(texto: str, max_tokens: int = 300) -> str:
    """
    Recibe el texto concatenado de observaciones de un caso.
    Retorna un resumen en español de máximo max_tokens tokens.
    Lanza IANoDisponibleError si el backend no responde.
    """
```

```python
class IANoDisponibleError(Exception):
    """Se lanza cuando el backend de IA no está accesible."""
```

### 4.3 Implementación: tres estrategias en orden de preferencia

El módulo intenta cada estrategia en orden; si falla, pasa a la siguiente.

```
Estrategia 1: Variable de entorno IA_API_URL configurada
  → POST a endpoint externo compatible con OpenAI Chat Completions
  → Timeout: 10 segundos
  → Si falla (timeout, 4xx, 5xx): pasar a estrategia 2

Estrategia 2: Groq API (si IA_PROVIDER=groq y IA_API_KEY presente)
  → Modelo: llama3-8b-8192 (gratuito en capa free de Groq)
  → Timeout: 15 segundos
  → Si falla: pasar a estrategia 3

Estrategia 3: Resumen local determinístico (sin IA)
  → Extrae las primeras 3 oraciones de cada observación
  → Prefija con "Resumen automático (sin IA): ..."
  → Nunca falla
```

La estrategia 3 garantiza que la función siempre retorna algo útil aunque no haya red ni API key.

### 4.4 Prompt base

```
Eres un asistente de apoyo psicosocial del SENA. 
Resume en máximo 5 oraciones las siguientes observaciones clínicas de un caso, 
destacando: estado emocional general, intervenciones realizadas y evolución del caso. 
Usa lenguaje profesional y neutral.

Observaciones:
{texto}
```

### 4.5 Configuración en `settings.py`

```python
# IA — valores por defecto (sin costo, funciona offline con estrategia 3)
IA_PROVIDER   = os.environ.get('IA_PROVIDER', 'local')
IA_API_URL    = os.environ.get('IA_API_URL', '')
IA_API_KEY    = os.environ.get('IA_API_KEY', '')
IA_TIMEOUT    = int(os.environ.get('IA_TIMEOUT', '10'))
```

---

## 5. Templates

### 5.1 Árbol de herencia

```
base.html
  ├── registration/login.html
  ├── atenciones/home.html
  ├── atenciones/lista_aprendices.html
  ├── atenciones/crear_aprendiz.html
  ├── atenciones/detalle_aprendiz.html   ← muestra resumen si está en contexto
  ├── atenciones/crear_atencion.html
  ├── atenciones/crear_seguimiento.html
  ├── atenciones/mis_atenciones.html
  └── atenciones/dashboard.html          ← añade formulario de filtro por periodo
```

### 5.2 Cambios en `dashboard.html`

Añadir sobre los totales existentes un formulario GET de filtro de periodo:

```html
<form method="get" class="row g-2 align-items-end mb-4">
  <div class="col-auto">
    <label class="form-label">Desde</label>
    <input type="date" name="fecha_inicio" class="form-control"
           value="{{ fecha_inicio }}" max="{{ hoy }}">
  </div>
  <div class="col-auto">
    <label class="form-label">Hasta</label>
    <input type="date" name="fecha_fin" class="form-control"
           value="{{ fecha_fin }}" max="{{ hoy }}">
  </div>
  <div class="col-auto">
    <button type="submit" class="btn btn-success">Filtrar</button>
    <a href="{% url 'dashboard' %}" class="btn btn-outline-secondary">Limpiar</a>
  </div>
</form>
```

La tabla de "Atenciones por Profesional" muestra el subtítulo:
`"Periodo: {{ fecha_inicio }} – {{ fecha_fin }}"`

### 5.3 Cambios en `detalle_aprendiz.html`

Añadir un botón "Resumir caso con IA" junto al encabezado del aprendiz:

```html
<a href="{% url 'resumir_caso' aprendiz.pk %}"
   class="btn btn-outline-primary btn-sm">
  <i class="bi bi-stars"></i> Resumir caso con IA
</a>
```

Y, si el contexto contiene `resumen`, mostrarlo en un callout antes del listado de atenciones:

```html
{% if resumen %}
<div class="alert alert-primary">
  <h6><i class="bi bi-stars"></i> Resumen del caso (IA)</h6>
  <p class="mb-0">{{ resumen }}</p>
</div>
{% endif %}
```

---

## 6. Flujo de datos completo por historia de usuario

### HU-01 — Registrar atención

```
Usuario rellena form → POST /atenciones/nueva/
  views.py:crear_atencion
    1. Validar campos obligatorios → error si falta alguno
    2. Parsear fecha → error si inválida
    3. Validar fecha ≤ hoy → error si futura
    4. Atencion.objects.create(profesional=request.user, ...)
    5. redirect detalle_aprendiz
```

### HU-02 — Buscar y ver historial

```
GET /aprendices/?q=texto
  views.py:lista_aprendices
    Aprendiz.objects.filter(Q(documento|nombre|ficha)__icontains=q)
    → lista_aprendices.html

GET /aprendices/<pk>/
  views.py:detalle_aprendiz
    aprendiz.atenciones.all().prefetch_related('seguimientos')
    → detalle_aprendiz.html
```

### HU-03 — Registrar seguimiento

```
Usuario pulsa "+ Seguimiento" → GET /seguimiento/<atencion_id>/
  views.py:crear_seguimiento
    1. get_object_or_404(Atencion, pk=atencion_id)
    2. _puede_escribir_sobre_atencion? → redirect si no
    3. POST: validar fecha_str, observaciones
    4. fecha > hoy → error
    5. fecha < atencion.fecha → error
    6. Seguimiento.objects.create(profesional=request.user, ...)
    7. redirect detalle_aprendiz
```

### HU-04 — Dashboard con filtro de periodo

```
GET /dashboard/?fecha_inicio=...&fecha_fin=...
  views.py:dashboard
    1. _es_coordinador_o_admin? → redirect si no
    2. Parsear y validar rango de fechas → default mes actual
    3. Atencion.objects.filter(fecha__range=...).annotate(...)
    4. Totales globales (sin filtro)
    5. render dashboard.html
```

### HU-05 — Control de roles

```
Cada vista protegida:
  @login_required → redirect /login/ si no autenticado
  _es_coordinador_o_admin(user) → guard para dashboard
  _puede_escribir_sobre_atencion(user, atencion) → guard para seguimientos
  Template: {% if user.rol == 'coordinador' or ... %} para botones
```

### HU-06 — Resumen con IA *(nueva)*

```
GET /aprendices/<pk>/resumir/
  views.py:resumir_caso
    1. get_object_or_404(Aprendiz, pk=pk)
    2. Recopilar observaciones (atenciones + seguimientos, orden cronológico)
    3. Sin texto → redirect con mensaje info
    4. ia_service.resumir(texto_concatenado)
       ├─ Éxito → render detalle_aprendiz con resumen=...
       └─ IANoDisponibleError → redirect con messages.warning
```

---

## 7. Seguridad y restricciones

| Área | Implementación |
|------|----------------|
| Autenticación | `django.contrib.auth` + `@login_required` |
| CSRF | Middleware activo; todos los `<form>` tienen `{% csrf_token %}` |
| XSS | Auto-escape de Django en templates; sin `{% autoescape off %}` |
| Inyección SQL | Solo ORM de Django; sin `raw()` ni `extra()` |
| Secretos | `IA_API_KEY` en variable de entorno; nunca en `settings.py` ni en código fuente |
| Borrado de datos | `on_delete=PROTECT`; sin vistas ni URLs de borrado |
| Manipulación de ownership | `profesional` asignado en vista, nunca desde POST body |
| Acceso no autorizado | Redirige con `messages.error/warning`; nunca HTTP 403 silencioso |

---

## 8. Convenciones de código

- Un módulo nuevo por responsabilidad: `ia_service.py` para todo lo de IA.
- Helpers de permisos en la parte superior de `views.py`, antes de cualquier vista.
- Variables de contexto en español para los templates (`fecha_inicio`, `por_profesional`, `resumen`).
- Mensajes al usuario siempre en español, específicos (incluyen el valor problemático cuando ayuda).
- `date.fromisoformat()` para parsear fechas del POST; captura `ValueError` explícitamente.
- `get_object_or_404` para todos los lookups por PK expuesto en URL.

---

## 9. Qué no cambia

- Esquema de base de datos: sin migraciones nuevas.
- `models.py`: sin modificaciones.
- `urls.py`: solo se añade la ruta `resumir_caso`.
- `base.html`: sin cambios estructurales.
- `settings.py`: solo se añaden las cuatro variables de IA al final.

---

*Generado con Kiro · Design psicosocial v1.0*
