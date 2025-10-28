from django.urls import path
from . import views

# Define el nombre del namespace para usarlo en las etiquetas {% url %}
app_name = 'busqueda'

urlpatterns = [
    # Mapea la URL base (ej: /busqueda/) a la vista busqueda_inicio
    path('', views.busqueda_inicio, name='inicio'),
]
