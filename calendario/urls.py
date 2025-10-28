# calendario/urls.py
from django.urls import path
from . import views

app_name = 'calendario'

urlpatterns = [
    # Vistas principales
    path('', views.calendario_principal, name='calendario_principal'),
    path('<str:vista>/', views.calendario_principal, name='calendario_vista'),
    path('<str:vista>/<int:año>/<int:mes>/', views.calendario_principal, name='calendario_mes'),
    path('<str:vista>/<int:año>/<int:mes>/<int:dia>/', views.calendario_principal, name='calendario_dia'),

    # API para eventos
    path('api/eventos/', views.obtener_eventos_json, name='api_eventos'),

    # NUEVA: API para filtros rápidos
    path('api/filtros/actualizar/', views.actualizar_filtros_rapido, name='actualizar_filtros'),

    # Gestión de eventos personales
    path('evento/nuevo/', views.CrearEventoPersonal.as_view(), name='crear_evento'),
    path('evento/editar/<int:pk>/', views.EditarEventoPersonal.as_view(), name='editar_evento'),
    path('evento/eliminar/<int:pk>/', views.EliminarEventoPersonal.as_view(), name='eliminar_evento'),

    # Configuración
    path('configuracion/', views.configuracion_calendario, name='configuracion'),
]