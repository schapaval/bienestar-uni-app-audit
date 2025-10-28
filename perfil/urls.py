from django.urls import path
from . import views

app_name = 'perfil_bu'

urlpatterns = [
    # Nueva ruta principal para el menú de perfil
    path('', views.perfil_main, name='main'),

    # Nueva ruta para el dashboard de actividades (lo que era antes el index)
    path('actividades/', views.dashboard_actividades, name='dashboard_actividades'),
]
