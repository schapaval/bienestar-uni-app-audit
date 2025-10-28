from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from gestion.models import Actividad
from deportes.models import InscripcionDeporte
from psicologia.models import CupoCita
from psu.models import InscripcionActividad
from cad.models import InscripcionCAD  # ← NUEVA IMPORTACIÓN
from users.models import EstudiantePerfil

User = get_user_model()

@login_required
def perfil_main(request):
    """
    Vista principal del perfil que actúa como un HUB de navegación.
    Muestra información básica y botones de navegación a las secciones.
    """
    usuario = request.user

    # Determinar si el usuario es un gestor (colaborador o psicólogo)
    es_gestor = usuario.tipo_usuario in ['colaborador', 'psicologo']

    # Obtener el objeto de perfil específico del estudiante si aplica
    perfil_estudiante = None
    if usuario.tipo_usuario == 'estudiante':
        try:
            perfil_estudiante = EstudiantePerfil.objects.get(user=usuario)
        except EstudiantePerfil.DoesNotExist:
            perfil_estudiante = None

    contexto = {
        'usuario': usuario,
        'es_gestor': es_gestor,
        'perfil_estudiante': perfil_estudiante,
    }
    return render(request, 'perfil/perfil_main.html', contexto)


@login_required
def dashboard_actividades(request):
    """
    Dashboard del usuario. Muestra sus actividades inscritas o creadas.
    """
    usuario = request.user

    # Determinar si el usuario es gestor
    es_gestor = usuario.tipo_usuario in ['colaborador', 'psicologo']

    actividades_inscritas = []
    citas_psicologicas = []
    actividades_psu = []
    actividades_cad = []
    actividades_creadas = []
    perfil_estudiante = None

    if not es_gestor:
        # Lógica para Estudiantes: Obtener todas sus inscripciones activas
        actividades_inscritas = InscripcionDeporte.objects.filter(
            estudiante=usuario
        ).select_related('horario', 'horario__deporte').order_by('-fecha_inscripcion')

        # Obtener citas psicológicas reservadas
        citas_psicologicas = CupoCita.objects.filter(
            estudiante=usuario,
            reservado=True
        ).select_related('psicologo', 'psicologo__usuario').order_by('dia', 'horario')

        # Obtener actividades PSU inscritas
        actividades_psu = InscripcionActividad.objects.filter(
            estudiante=usuario
        ).select_related('actividad').order_by('-fecha_inscripcion')

        # Obtener actividades CAD inscritas
        actividades_cad = InscripcionCAD.objects.filter(
            estudiante=usuario
        ).select_related('horario', 'horario__actividad').order_by('-fecha_inscripcion')

    else:
        # Lógica para Gestores (si es necesario)
        pass

    total_actividades = (len(actividades_inscritas) +
                         len(citas_psicologicas) +
                         len(actividades_psu) +
                         len(actividades_cad))

    context = {
        'usuario': usuario,
        'es_gestor': es_gestor,
        'perfil_estudiante': perfil_estudiante,
        'actividades_inscritas': actividades_inscritas,
        'citas_psicologicas': citas_psicologicas,
        'actividades_psu': actividades_psu,
        'actividades_cad': actividades_cad,
        'actividades_creadas': actividades_creadas,
        'total_actividades': total_actividades,
    }

    return render(request, 'perfil/dashboard_actividades.html', context)