# Sistema de Consolidado y Seguimiento de Atenciones Psicosociales

**Caso 6 · RETO C · Unleashed Junior Hackathon SENA – CGMLTI**

Aplicación web para que profesionales psicosociales del SENA registren, consulten y hagan seguimiento a las atenciones brindadas a aprendices. Incluye un dashboard de estadísticas para coordinadores y una función de IA que resume el historial de un caso.

> **Todos los datos son 100 % inventados.** El sistema no procesa ni almacena información real de personas.

---

## Tecnologías

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.10+ · Django 6.1 |
| Base de datos | SQLite (incluida, sin instalación adicional) |
| Frontend | Bootstrap 5.3 · Bootstrap Icons · Inter (Google Fonts) |
| Exportación | openpyxl 3.1 — genera archivos `.xlsx` |
| IA | Groq API (llama3-8b-8192) · fallback local sin dependencias externas |

---

## Requisitos previos

- Python 3.10 o superior — [python.org/downloads](https://www.python.org/downloads/)
- `pip` (incluido con Python)
- Git (opcional, solo si clonas el repositorio)

---

## Instalación

### 1. Obtener el código

```bash
git clone <URL-del-repositorio>
cd hackathon_caso6
```

O descomprime el ZIP del proyecto y entra a la carpeta.

### 2. Crear y activar el entorno virtual

```bash
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

El archivo `requirements.txt` incluye todas las dependencias necesarias:

```
django
openpyxl
```

> La función de IA usa `urllib` de la biblioteca estándar de Python; no requiere dependencias adicionales.

### 4. Aplicar migraciones

```bash
python manage.py migrate
```

### 5. Cargar datos de prueba

```bash
python manage.py cargar_datos
```

Crea tres usuarios y ocho aprendices con atenciones y seguimientos inventados. El comando es idempotente: ejecutarlo más de una vez no duplica datos.

### 6. Iniciar el servidor

```bash
python manage.py runserver
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000) en el navegador.

---

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| `profesional1` | `123456` | Profesional Psicosocial |
| `profesional2` | `123456` | Profesional Psicosocial |
| `coordinador1` | `123456` | Coordinador |

Para acceder al panel de administración de Django, crea un superusuario:

```bash
python manage.py createsuperuser
```

---

## Funcionalidades del MVP

### Todos los usuarios autenticados
- **Registrar aprendiz** — documento, nombre, ficha y programa de formación.
- **Buscar aprendiz** — búsqueda parcial por documento, nombre o ficha.
- **Ver historial completo** — todas las atenciones y sus seguimientos, en orden cronológico.
- **Registrar atención** — aprendiz, fecha (no futura), motivo y observaciones. El profesional queda registrado automáticamente.
- **Registrar seguimiento** — asociado a una atención existente; la fecha no puede ser anterior a la atención ni futura.
- **Resumir caso con IA** — genera un resumen de las observaciones de un aprendiz desde su historial.

### Solo coordinador / administrador
- **Dashboard** — KPIs en tiempo real (aprendices, atenciones, seguimientos, tasa de atención), tabla de atenciones por profesional con barras de progreso, distribución por programa de formación, todo filtrable por rango de fechas con accesos rápidos (mes actual, últimos 30 días, este año).
- **Exportar Excel** — descarga `.xlsx` con encabezados formateados desde la lista de aprendices y la lista de atenciones.

### Control de permisos
- Un profesional solo puede agregar seguimientos a sus propias atenciones.
- El coordinador puede agregar seguimientos a cualquier atención.
- Ningún usuario puede eliminar atenciones, seguimientos ni aprendices.

---

## Estructura del proyecto

```
hackathon_caso6/
│
├── atenciones/                  # App principal
│   ├── models.py                # Usuario, Aprendiz, Atencion, Seguimiento
│   ├── views.py                 # Todas las vistas (login, CRUD, dashboard, IA, exportación)
│   ├── urls.py                  # Rutas de la app
│   ├── ia_service.py            # Módulo de resumen con IA (Groq + fallback local)
│   ├── admin.py                 # Configuración del panel de administración
│   └── management/
│       └── commands/
│           └── cargar_datos.py  # Datos de prueba inventados
│
├── hackathon_caso6/             # Configuración del proyecto Django
│   ├── settings.py
│   └── urls.py
│
├── templates/
│   ├── base.html                # Layout base con navbar, dropdown de usuario y mensajes
│   ├── registration/
│   │   └── login.html
│   └── atenciones/
│       ├── home.html
│       ├── lista_aprendices.html
│       ├── detalle_aprendiz.html
│       ├── crear_aprendiz.html
│       ├── crear_atencion.html
│       ├── crear_seguimiento.html
│       ├── mis_atenciones.html
│       └── dashboard.html
│
├── static/
│   └── css/
│       └── custom.css           # Sistema de diseño: tokens, componentes, layout
│
├── requirements.txt             # django · openpyxl
├── manage.py
└── README.md
```

---

## Función de IA — Resumen de caso

El botón **"Resumir caso con IA"** en el historial de cada aprendiz genera un párrafo que destaca el estado emocional, las intervenciones realizadas y la evolución del caso.

El módulo `ia_service.py` intenta tres estrategias en orden:

1. **Groq API** (`llama3-8b-8192`) — gratuita, requiere API key.
2. **Endpoint propio** compatible con OpenAI Chat Completions.
3. **Resumen local** — extrae las oraciones más relevantes del texto sin ninguna conexión externa. **Siempre disponible**, incluso sin internet ni API key.

Para activar Groq en la demo (opcional), registra tu clave en [console.groq.com](https://console.groq.com) y configura las variables de entorno antes de iniciar el servidor:

```bash
# Windows (PowerShell)
$env:IA_PROVIDER = "groq"
$env:IA_API_KEY  = "gsk_TuClaveAqui"
python manage.py runserver
```

```bash
# macOS / Linux
IA_PROVIDER=groq IA_API_KEY=gsk_TuClaveAqui python manage.py runserver
```

Sin esas variables, el sistema genera el resumen en modo local con los datos de prueba cargados. El badge en la interfaz indica el modo activo ("IA activa" o "Modo local — sin API").

---

## Reglas de negocio clave

- El historial **nunca se borra** (`on_delete=PROTECT` en todos los modelos).
- El campo `profesional` se asigna automáticamente al usuario que crea el registro; no es editable.
- Las fechas de atención y seguimiento no pueden ser futuras.
- La fecha de un seguimiento no puede ser anterior a la fecha de la atención a la que pertenece.

---

## Pruebas unitarias

El archivo `atenciones/tests.py` está preparado para extenderse con `django.test.TestCase`.

Para ejecutar las pruebas:

```bash
python manage.py test atenciones
```

Actualmente el conjunto de pruebas está vacío; los flujos críticos se verifican manualmente con los usuarios de prueba según la lista de verificación en `.kiro/specs/psicosocial/tasks.md`.

---

*Unleashed Junior Hackathon · SENA CGMLTI · 2026*
