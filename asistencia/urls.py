# asistencia/urls.py
from django.urls import path
from . import views

app_name = 'asistencia'

urlpatterns = [
    path('', views.dashboard_asistencia, name='dashboard'),
    path('manual/', views.tomar_asistencia_manual, name='tomar_manual'),
    path('registrar/<str:username>/', views.registrar_estudiante, name='registrar_estudiante'),
    path('exito/<int:registro_id>/', views.exito_registro, name='exito_registro'),
    path('qr/generar/', views.generar_qr_session, name='generar_qr'),
    path('qr/mostrar/<int:session_id>/', views.mostrar_qr, name='mostrar_qr'),
    path('qr/<str:qr_code>/', views.escanear_qr, name='escanear_qr'),
    path('historial/', views.historial_asistencia, name='historial'),
    path('exito-qr/<int:registro_id>/', views.exito_qr, name='exito_qr'),
    path('reportes/', views.reportes_actividades, name='reportes_actividades'),
    path('reportes/<str:actividad_tipo>/<int:actividad_id>/', views.detalle_actividad, name='detalle_actividad'),
    path('reportes/<str:actividad_tipo>/<int:actividad_id>/exportar/', views.exportar_reporte_actividad, name='exportar_reporte_actividad'),
]