from django.urls import path
from . import views

app_name = 'gestion'

urlpatterns = [
    # Nueva URL para el Hub de Gestión
    path('', views.gestion_hub, name='gestion_hub'),

    # Actividades del Gestor/Profesor (existentes)
    path('crear/', views.crear_actividad, name='crear_actividad'),
    path('lista/', views.lista_actividades, name='lista_actividades'),
    path('editar/<int:pk>/', views.editar_actividad, name='editar_actividad'),
    path('eliminar/<int:pk>/', views.eliminar_actividad, name='eliminar_actividad'),
]
