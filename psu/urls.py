# psu/urls.py
from django.urls import path
from . import views

app_name = 'psu'

urlpatterns = [
    path('', views.lista_actividades, name='lista_actividades'),
    path('detalle/<int:actividad_id>/', views.detalle_actividad, name='detalle_actividad'),
    path('manager/', views.actividad_manager_view, name='actividad_manager_view'),
    # Nuevas URLs para inscripción
    path('inscribir/<int:actividad_id>/', views.inscribir_actividad, name='inscribir_actividad'),
    path('cancelar/<int:actividad_id>/', views.cancelar_inscripcion, name='cancelar_inscripcion'),
    path('inscritos/<int:actividad_id>/', views.ver_inscritos, name='ver_inscritos'),
]