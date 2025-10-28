from django.urls import path
from . import views

app_name = 'psicologia'

urlpatterns = [
    path('', views.psicologia_inicio, name='psicologia_inicio'),
    path('crear-cita/', views.crear_cita, name='crear_cita'),
    path('gestion-citas/', views.gestion_citas, name='gestion_citas'),
    path('mis-citas/', views.mis_citas, name='mis_citas'),
    path('reservar/<int:cita_id>/', views.reservar_cita, name='reservar_cita'),
    path('cancelar/<int:cita_id>/', views.cancelar_cita, name='cancelar_cita'),
]