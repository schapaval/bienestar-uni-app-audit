from django.urls import path
from . import views

urlpatterns = [
    # Muestra el perfil del estudiante y sus actividades inscritas
    path('perfil/', views.perfil_usuario, name='perfil'),

    # Puedes añadir URLs para edición de perfil o login/logout aquí en el futuro.
]
