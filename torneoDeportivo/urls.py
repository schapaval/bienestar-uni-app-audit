from django.urls import path
from . import views

# AÑADIR ESTA LÍNEA para registrar el namespace
app_name = 'torneoDeportivo'

urlpatterns = [
    # 0. RUTA PRINCIPAL (HUB DE TORNEOS)
    # Ejemplo: /torneoDeportivo/
    path('', views.torneo_index, name='torneo_index'),

    # Vista de gestión
    path('manager/', views.torneo_manager, name='torneo_manager_view'),

    # 1. Ruta para la TABLA DE POSICIONES
    # Ejemplo: /torneoDeportivo/copa-pony/tabla/
    path('<slug:torneo_slug>/tabla/', views.torneo_tabla, name='torneo_tabla'),

    # 2. Ruta para los PARTIDOS (la vista por defecto de un torneo específico)
    # Ejemplo: /torneoDeportivo/copa-pony/
    path('<slug:torneo_slug>/', views.torneo_partidos, name='torneo_partidos'),

    # 3. Ruta para ESTADÍSTICAS
    # Ejemplo: /torneoDeportivo/copa-pony/estadisticas/
    path('<slug:torneo_slug>/estadisticas/', views.torneo_estadisticas, name='torneo_estadisticas'),

    # 4. Ruta para EDITAR PARTIDOS (solo colaboradores)
    path('<slug:torneo_slug>/editar/', views.torneo_editar_partidos, name='torneo_editar_partidos'),

    # 5. Ruta para DASHBOARD DE EQUIPOS
    path('equipos/dashboard/', views.equipo_dashboard, name='equipo_dashboard'),
    path('equipos/dashboard/<int:equipo_id>/', views.equipo_dashboard, name='equipo_dashboard_detalle'),
]
