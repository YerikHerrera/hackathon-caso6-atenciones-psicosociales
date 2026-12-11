# Proyecto: Sistema de Consolidado y Seguimiento de Atenciones Psicosociales (Caso 6 - RETO C)

## Contexto
Aplicación web Django + SQLite + Bootstrap 5 para el Unleashed Junior Hackathon SENA.
Equipo de 2 personas. Tiempo muy limitado. Priorizar MVP funcional sobre perfección.

## Stack obligatorio
- Backend: Django (AUTH_USER_MODEL personalizado)
- Base de datos: SQLite
- Frontend: Bootstrap 5 + templates Django
- Roles: profesional, coordinador, administrador

## Reglas de negocio críticas (NO negociables)
- Solo se usan datos 100% inventados de aprendices.
- El historial de atenciones y seguimientos NUNCA se borra (usar PROTECT o soft-delete).
- El profesional solo puede crear/editar sus propios registros.
- El coordinador puede ver estadísticas y todos los historiales.
- Toda atención y seguimiento debe registrar automáticamente el profesional que la realizó.
- Campos obligatorios: aprendiz, fecha, motivo y observaciones en atenciones.
- Los seguimientos deben asociarse obligatoriamente a una atención existente.

## Prioridades del MVP
1. Login + roles
2. Registrar atención
3. Buscar aprendiz (documento o nombre) + ver historial completo
4. Registrar seguimiento
5. Dashboard sencillo de estadísticas (por profesional / periodo)
6. Función de IA: resumir observaciones de un caso
7. Permisos estrictos por rol

## Estilo de código
- Código limpio y legible
- Comentarios solo cuando aporten valor
- Validaciones claras con mensajes de error en español
- No agregar funcionalidades fuera del alcance del RETO C