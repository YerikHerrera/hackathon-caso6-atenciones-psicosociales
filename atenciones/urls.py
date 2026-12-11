from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    path('aprendices/', views.lista_aprendices, name='lista_aprendices'),
    path('aprendices/nuevo/', views.crear_aprendiz, name='crear_aprendiz'),
    path('aprendices/<int:pk>/', views.detalle_aprendiz, name='detalle_aprendiz'),
    path('aprendices/<int:pk>/resumir/', views.resumir_caso, name='resumir_caso'),
    path('aprendices/exportar/', views.exportar_aprendices_xlsx, name='exportar_aprendices_xlsx'),

    path('atenciones/nueva/', views.crear_atencion, name='crear_atencion'),
    path('atenciones/nueva/<int:aprendiz_id>/', views.crear_atencion, name='crear_atencion_aprendiz'),
    path('atenciones/', views.mis_atenciones, name='mis_atenciones'),
    path('atenciones/exportar/', views.exportar_atenciones_xlsx, name='exportar_atenciones_xlsx'),
    
    path('seguimiento/<int:atencion_id>/', views.crear_seguimiento, name='crear_seguimiento'),
    
    path('dashboard/', views.dashboard, name='dashboard'),
]

