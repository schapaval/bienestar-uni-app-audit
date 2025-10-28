from django.urls import path
from . import views

urlpatterns = [
    # 1. Muestra la lista de deportes (URL base)
    path('', views.inicio, name='inicio'),

    # 2. Muestra los detalles de un deporte específico (usando su ID)
    path('detalle/<int:deporte_id>/', views.detalle_deporte, name='detalle_deporte'),

    path('inscribir/<int:horario_id>/', views.inscribir_horario, name='inscribir_horario'),

]
