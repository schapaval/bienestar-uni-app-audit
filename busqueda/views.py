from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse

# La búsqueda y el dashboard de navegación rápida deben ser accesibles
# para usuarios logueados.
@login_required
def busqueda_inicio(request: HttpRequest) -> HttpResponse:
    """
    Renderiza el dashboard principal de la aplicación de búsqueda.
    Este actúa como un centro de navegación rápida hacia los servicios clave
    de Bienestar Universitario (Deportes, Psicología, CADI, etc.).
    """
    # La plantilla a renderizar es la que creamos: busqueda/templates/busqueda/busqueda_dashboard.html
    return render(request, 'busqueda/busqueda_dashboard.html')

# Si más adelante necesitas implementar la lógica de búsqueda,
# agregarías una nueva función aquí.
