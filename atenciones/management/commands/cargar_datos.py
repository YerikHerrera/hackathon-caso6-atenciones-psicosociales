from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from atenciones.models import Aprendiz, Atencion, Seguimiento
from datetime import date, timedelta

Usuario = get_user_model()

class Command(BaseCommand):
    help = 'Carga datos inventados de prueba para el Caso 6'

    def handle(self, *args, **options):
        # Crear usuarios
        if not Usuario.objects.filter(username='profesional1').exists():
            p1 = Usuario.objects.create_user(
                username='profesional1',
                password='123456',
                first_name='Ana',
                last_name='Martínez',
                email='ana.martinez@sena.edu.co',
                rol='profesional'
            )
            self.stdout.write('Usuario profesional1 creado')
        else:
            p1 = Usuario.objects.get(username='profesional1')

        if not Usuario.objects.filter(username='profesional2').exists():
            p2 = Usuario.objects.create_user(
                username='profesional2',
                password='123456',
                first_name='Carlos',
                last_name='Ramírez',
                email='carlos.ramirez@sena.edu.co',
                rol='profesional'
            )
            self.stdout.write('Usuario profesional2 creado')
        else:
            p2 = Usuario.objects.get(username='profesional2')

        if not Usuario.objects.filter(username='coordinador1').exists():
            Usuario.objects.create_user(
                username='coordinador1',
                password='123456',
                first_name='Laura',
                last_name='Gómez',
                email='laura.gomez@sena.edu.co',
                rol='coordinador'
            )
            self.stdout.write('Usuario coordinador1 creado')

        # Aprendices inventados
        aprendices_data = [
            {'documento': '1001234567', 'nombre': 'María Fernanda López', 'ficha': '2556789', 'programa': 'Análisis y Desarrollo de Software'},
            {'documento': '1002345678', 'nombre': 'Juan Camilo Pérez', 'ficha': '2556790', 'programa': 'Análisis y Desarrollo de Software'},
            {'documento': '1003456789', 'nombre': 'Sofía Andrea Morales', 'ficha': '2556791', 'programa': 'Gestión de Redes de Datos'},
            {'documento': '1004567890', 'nombre': 'Andrés Felipe Ruiz', 'ficha': '2556792', 'programa': 'Diseño de Medios Interactivos'},
            {'documento': '1005678901', 'nombre': 'Valentina Castro', 'ficha': '2556793', 'programa': 'Análisis y Desarrollo de Software'},
            {'documento': '1006789012', 'nombre': 'Diego Alejandro Vargas', 'ficha': '2556794', 'programa': 'Sistemas'},
            {'documento': '1007890123', 'nombre': 'Camila Andrea Jiménez', 'ficha': '2556795', 'programa': 'Gestión Administrativa'},
            {'documento': '1008901234', 'nombre': 'Sebastián Torres', 'ficha': '2556796', 'programa': 'Análisis y Desarrollo de Software'},
        ]

        aprendices = []
        for data in aprendices_data:
            obj, created = Aprendiz.objects.get_or_create(documento=data['documento'], defaults=data)
            aprendices.append(obj)
            if created:
                self.stdout.write(f'Aprendiz {obj.nombre} creado')

        # Atenciones inventadas
        if Atencion.objects.count() == 0:
            hoy = date.today()
            atenciones = [
                Atencion(aprendiz=aprendices[0], profesional=p1, fecha=hoy - timedelta(days=20),
                         motivo='Dificultades de adaptación', 
                         observaciones='La aprendiz manifiesta ansiedad por el cambio de modalidad y carga académica. Se realizó escucha activa y se orientó sobre técnicas de organización del tiempo.'),
                Atencion(aprendiz=aprendices[1], profesional=p1, fecha=hoy - timedelta(days=15),
                         motivo='Orientación vocacional',
                         observaciones='Consulta sobre continuidad en el programa. Se exploraron intereses y se reforzó la motivación hacia el perfil de desarrollo de software.'),
                Atencion(aprendiz=aprendices[2], profesional=p2, fecha=hoy - timedelta(days=12),
                         motivo='Conflictos familiares',
                         observaciones='Situación de tensión en el hogar que afecta el rendimiento. Se brindó contención emocional y se acordó seguimiento semanal.'),
                Atencion(aprendiz=aprendices[0], profesional=p1, fecha=hoy - timedelta(days=5),
                         motivo='Seguimiento de adaptación',
                         observaciones='Mejora en la organización del tiempo. Continúa presentando nerviosismo ante evaluaciones. Se trabajó respiración y reestructuración cognitiva básica.'),
                Atencion(aprendiz=aprendices[4], profesional=p2, fecha=hoy - timedelta(days=3),
                         motivo='Baja motivación',
                         observaciones='Aprendiz refiere desmotivación general y falta de sentido. Se exploraron metas personales y se estableció un plan de pequeños logros semanales.'),
            ]
            Atencion.objects.bulk_create(atenciones)
            self.stdout.write('5 atenciones de prueba creadas')

            at1 = Atencion.objects.first()
            Seguimiento.objects.create(
                atencion=at1,
                profesional=p1,
                fecha=hoy - timedelta(days=10),
                observaciones='Seguimiento telefónico. La aprendiz reporta mejor manejo de la ansiedad. Continúa aplicando las técnicas de respiración.'
            )
            self.stdout.write('1 seguimiento de prueba creado')

        self.stdout.write(self.style.SUCCESS('Datos de prueba cargados correctamente'))
