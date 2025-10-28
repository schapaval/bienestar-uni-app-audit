from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Perfil # Importamos el modelo Perfil
from deportes.models import InscripcionDeporte # Importaremos este modelo en la sig. sección

@login_required
def perfil_usuario(request):
    """
    Muestra la información del perfil del usuario y sus actividades inscritas.
    """
    # Se asegura de que el perfil exista (se puede crear automáticamente al registrarse)
    perfil = get_object_or_404(Perfil, user=request.user)

    # Obtener todas las actividades inscritas por este usuario
    actividades_inscritas = InscripcionDeporte.objects.filter(
        estudiante=request.user
    ).select_related('horario__deporte')

    context = {
        'perfil': perfil,
        'actividades_inscritas': actividades_inscritas,
    }
    return render(request, 'usuarios/perfil.html', context)
