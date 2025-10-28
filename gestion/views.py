from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.urls import reverse

# Función para verificar si el usuario es un gestor (is_staff)
def is_gestor(user):
    return user.is_staff

@user_passes_test(is_gestor)
def gestion_hub(request):
    """Muestra el panel central de navegación para todas las herramientas de gestión."""
    # Puedes añadir lógica aquí para verificar permisos o pasar datos si es necesario
    return render(request, 'gestion/gestion_hub.html')

@user_passes_test(is_gestor)
def crear_actividad(request):
    messages.info(request, "Funcionalidad 'Crear Actividad' pendiente de implementación.")
    # Redirigir al Hub o a donde tenga sentido
    return redirect(reverse('gestion:gestion_hub'))

@user_passes_test(is_gestor)
def lista_actividades(request):
    messages.info(request, "Funcionalidad 'Lista/Gestionar Actividades' pendiente de implementación.")
    return redirect(reverse('gestion:gestion_hub'))

@user_passes_test(is_gestor)
def editar_actividad(request, pk):
    messages.info(request, f"Funcionalidad 'Editar Actividad {pk}' pendiente de implementación.")
    return redirect(reverse('gestion:gestion_hub'))

@user_passes_test(is_gestor)
def eliminar_actividad(request, pk):
    messages.info(request, f"Funcionalidad 'Eliminar Actividad {pk}' pendiente de implementación.")
    return redirect(reverse('gestion:gestion_hub'))
