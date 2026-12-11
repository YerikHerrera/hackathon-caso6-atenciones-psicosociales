from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Aprendiz, Atencion, Seguimiento

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'rol', 'is_staff')
    list_filter = ('rol', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Rol', {'fields': ('rol',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Rol', {'fields': ('rol',)}),
    )

@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = ('documento', 'nombre', 'ficha', 'programa', 'creado_en')
    search_fields = ('documento', 'nombre', 'ficha')

@admin.register(Atencion)
class AtencionAdmin(admin.ModelAdmin):
    list_display = ('aprendiz', 'profesional', 'fecha', 'motivo', 'creado_en')
    list_filter = ('fecha', 'profesional')
    search_fields = ('aprendiz__nombre', 'aprendiz__documento', 'motivo')

@admin.register(Seguimiento)
class SeguimientoAdmin(admin.ModelAdmin):
    list_display = ('atencion', 'profesional', 'fecha', 'creado_en')
    list_filter = ('fecha', 'profesional')
