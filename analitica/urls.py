# analitica/urls.py
from django.urls import path
from . import views

app_name = 'analitica'

urlpatterns = [
    path('', views.dashboard_popularidad, name='dashboard_popularidad'),
    path('completo/', views.dashboard_popularidad_completo, name='dashboard_completo'),
    path('reporte/<str:tipo_actividad>/', views.reporte_detallado_popularidad, name='reporte_detallado'),
    path('comparativo/<str:tipo_actividad>/', views.reporte_detallado_comparativo, name='reporte_comparativo'),
]