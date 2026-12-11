# Caso 6 – Sistema de Seguimiento de Atenciones Psicosociales
**Unleashed Junior Hackathon · SENA CGMLTI**

MVP funcional para el seguimiento de atenciones a aprendices (Dimensión Psicosocial).

---

## Requisitos

- Python 3.10+
- pip

## Instalación rápida (VS Code)

```bash
# 1. Crear entorno virtual (recomendado)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 2. Instalar dependencias
pip install django

# 3. Aplicar migraciones
python manage.py migrate

# 4. Cargar datos de prueba inventados
python manage.py cargar_datos

# 5. Crear superusuario (opcional, para el admin)
python manage.py createsuperuser

# 6. Ejecutar el servidor
python manage.py runserver
```

Abre el navegador en: **http://127.0.0.1:8000/**

---

## Usuarios de prueba

| Usuario        | Contraseña | Rol          |
|----------------|------------|--------------|
| profesional1   | 123456     | Profesional  |
| profesional2   | 123456     | Profesional  |
| coordinador1   | 123456     | Coordinador  |

---

## Funcionalidades implementadas

- Login con roles (profesional / coordinador)
- Registrar aprendices (datos 100% inventados)
- Buscar aprendiz por documento o nombre
- Ver historial completo de atenciones y seguimientos
- Registrar nueva atención
- Registrar seguimiento ligado a una atención
- Restricción básica de permisos
- Dashboard sencillo (coordinador)
- Datos de prueba precargados

---

## Estructura del proyecto

```
hackathon_caso6/
├── atenciones/          # App principal
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── management/commands/cargar_datos.py
├── templates/
├── manage.py
└── README.md
```

---

## Notas importantes

- **Solo datos inventados**. No se usa información real de aprendices.
- El historial no se borra (on_delete=PROTECT).
- Cada profesional queda asociado automáticamente a las atenciones/seguimientos que crea.

---

## Próximos pasos sugeridos (para el equipo)

1. Mejorar validaciones de permisos (solo editar lo propio)
2. Agregar función de IA: “Resumir observaciones del caso”
3. Mejorar el dashboard con gráficos
4. Video demo de máximo 3 minutos
