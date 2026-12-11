from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Usuario(AbstractUser):
    ROL_CHOICES = (
        ('profesional', 'Profesional Psicosocial'),
        ('coordinador', 'Coordinador'),
        ('admin', 'Administrador'),
    )
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='profesional')

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.rol})"


class Aprendiz(models.Model):
    documento = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    ficha = models.CharField(max_length=20, blank=True)
    programa = models.CharField(max_length=100, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.documento}"


class Atencion(models.Model):
    aprendiz = models.ForeignKey(Aprendiz, on_delete=models.PROTECT, related_name='atenciones')
    profesional = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='atenciones_realizadas')
    fecha = models.DateField()
    motivo = models.CharField(max_length=200)
    observaciones = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha', '-creado_en']
        verbose_name = 'Atención'
        verbose_name_plural = 'Atenciones'

    def __str__(self):
        return f"Atención {self.aprendiz.nombre} - {self.fecha}"


class Seguimiento(models.Model):
    atencion = models.ForeignKey(Atencion, on_delete=models.PROTECT, related_name='seguimientos')
    profesional = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='seguimientos_realizados')
    fecha = models.DateField()
    observaciones = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['fecha', 'creado_en']
        verbose_name = 'Seguimiento'
        verbose_name_plural = 'Seguimientos'

    def __str__(self):
        return f"Seguimiento {self.atencion.aprendiz.nombre} - {self.fecha}"
