from django.urls import path
from . import views

app_name = 'cad'

urlpatterns = [
    # Vistas públicas existentes
    path('', views.lista_actividades, name='lista_actividades'),
    path('detalle/<int:actividad_id>/', views.detalle_actividad, name='detalle_actividad'),
    path('inscribir/<int:horario_id>/', views.inscribir_horario, name='inscribir_horario'),
    path('manager/', views.cad_manager_view, name='cad_manager_view'),
    path('mis-inscripciones/', views.mis_inscripciones, name='mis_inscripciones'),

    # NUEVAS URLs para edición (solo CADI)
    path('edicion/', views.lista_edicion_actividades, name='lista_edicion_actividades'),
    path('editar/actividad/<int:pk>/', views.ActividadCADUpdateView.as_view(), name='editar_actividad'),
    path('editar/horario/<int:pk>/', views.HorarioCADUpdateView.as_view(), name='editar_horario'),
    path('eliminar/horario/<int:horario_id>/', views.eliminar_horario, name='eliminar_horario'),
    path('eliminar/actividad/<int:actividad_id>/', views.eliminar_actividad, name='eliminar_actividad'),
]