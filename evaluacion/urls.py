from django.urls import path
from . import views

app_name = 'evaluacion'

urlpatterns = [
    # Ruta principal para acceder al formulario de evaluación
    path('', views.evaluar_servicio, name='evaluar'),
]
