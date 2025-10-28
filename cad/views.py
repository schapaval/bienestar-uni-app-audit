from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.db import IntegrityError
from django.http import JsonResponse, HttpResponseBadRequest # Importaciones nuevas para el manager
import json # Importación nueva para el manager
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import UserPassesTestMixin

from .models import (
    ActividadCAD, HorarioActividadCAD, InscripcionCAD,
    TIPO_ACTIVIDAD_CHOICES, DIA_CHOICES # Importamos las constantes de CHOICES
)

# ==============================================================================
# VISTAS PÚBLICAS Y DE INSCRIPCIÓN (EXISTENTES)
# ==============================================================================

def lista_actividades(request):
    """
    Muestra la lista de actividades CAD, separadas por tipo.
    """
    actividades_artisticas = ActividadCAD.objects.filter(tipo='Artistica').order_by('nombre')
    actividades_deportivas = ActividadCAD.objects.filter(tipo='Deportiva').order_by('nombre')
    actividades_otros = ActividadCAD.objects.filter(tipo='Otro').order_by('nombre')

    contexto = {
        'artisticas': actividades_artisticas,
        'deportivas': actividades_deportivas,
        'otros': actividades_otros,
    }

    return render(request, 'cad/index.html', contexto)

def detalle_actividad(request, actividad_id):
    """
    Muestra los detalles de una actividad y sus horarios.
    """
    actividad = get_object_or_404(ActividadCAD, pk=actividad_id)
    horarios = actividad.horarios.all()
    horarios_inscritos_ids = []

    if request.user.is_authenticated:
        inscripciones_usuario = InscripcionCAD.objects.filter(
            estudiante=request.user,
            horario__in=horarios
        )
        horarios_inscritos_ids = [inscripcion.horario_id for inscripcion in inscripciones_usuario]

    contexto = {
        'actividad': actividad,
        'horarios': horarios,
        'horarios_inscritos_ids': horarios_inscritos_ids,
    }

    return render(request, 'cad/detalle.html', contexto)

@login_required
@require_http_methods(["POST"])
def inscribir_horario(request, horario_id):
    """
    Permite a un usuario autenticado inscribirse en un horario específico.
    """
    horario = get_object_or_404(HorarioActividadCAD, pk=horario_id)
    estudiante = request.user

    try:
        InscripcionCAD.objects.create(
            estudiante=estudiante,
            horario=horario,
            estado='Activa'
        )
        messages.success(request, f'¡Inscripción exitosa en {horario.actividad.nombre}!')


    except IntegrityError:
        messages.warning(request, f'Ya estás inscrito en este horario: {horario.actividad.nombre}.')

    except Exception as e:
        messages.error(request, f'Ocurrió un error al intentar inscribirte: {e}')

    return redirect('cad:detalle_actividad', actividad_id=horario.actividad.pk)

# ==============================================================================
# VISTAS DE PERFIL DE ESTUDIANTE (NUEVA)
# ==============================================================================

@login_required
def mis_inscripciones(request):
    """
    Muestra la lista de todas las inscripciones del estudiante logueado.
    """
    inscripciones = InscripcionCAD.objects.filter(estudiante=request.user).order_by('-fecha_inscripcion')
    contexto = {
        'inscripciones': inscripciones,
    }
    return render(request, 'cad/mis_inscripciones.html', contexto)


# ==============================================================================
# VISTAS DE GESTIÓN (SOLUCIÓN DEL ERROR Y NUEVAS)
# ==============================================================================

@login_required
@require_http_methods(["GET", "POST"])
def cad_manager_view(request):
    """
    (NUEVA) Gestiona la creación de Actividades CAD y Horarios CAD.
    GET: Renderiza el formulario de gestión, pasando las opciones de CHOICES.
    POST: Procesa las acciones de creación.
    """
    if request.method == 'GET':
        context = {
            'actividades': ActividadCAD.objects.all(),
            'ACTIVIDAD_TIPO_CHOICES': TIPO_ACTIVIDAD_CHOICES,
            'DIA_CHOICES': DIA_CHOICES,
        }
        return render(request, 'cad/actividad_manager.html', context)

    elif request.method == 'POST':
        # Asumiendo que el formulario envía un campo 'action' para distinguir la creación
        action = request.POST.get('action')

        if action == 'create_actividad':
            return create_actividad(request)

        elif action == 'create_horario':
            return create_horario(request)

        else:
            return HttpResponseBadRequest(json.dumps({'message': 'Acción no válida.'}), content_type="application/json")


def create_actividad(request):
    """Lógica auxiliar para crear una nueva ActividadCAD."""
    try:
        nombre = request.POST.get('nombre')
        tipo = request.POST.get('tipo')
        descripcion = request.POST.get('descripcion')
        imagen_url = request.POST.get('imagen_url')

        if not all([nombre, tipo, descripcion, imagen_url]):
            return JsonResponse({'message': 'Faltan campos obligatorios para la actividad.'}, status=400)

        ActividadCAD.objects.create(
            nombre=nombre,
            tipo=tipo,
            descripcion=descripcion,
            imagen_url=imagen_url
        )
        return JsonResponse({'message': f'Actividad CAD "{nombre}" creada con éxito.'}, status=200)

    except Exception as e:
        return JsonResponse({'message': f'Error del servidor al crear actividad: {str(e)}'}, status=500)


def create_horario(request):
    """Lógica auxiliar para crear un nuevo HorarioActividadCAD."""
    try:
        actividad_id = request.POST.get('actividad')
        dia = request.POST.get('dia')
        horario = request.POST.get('horario')
        espacio = request.POST.get('espacio')
        profesor = request.POST.get('profesor')

        if not all([actividad_id, dia, horario, espacio, profesor]):
            return JsonResponse({'message': 'Faltan campos obligatorios para el horario.'}, status=400)

        actividad = ActividadCAD.objects.get(pk=actividad_id)

        HorarioActividadCAD.objects.create(
            actividad=actividad,
            dia=dia,
            horario=horario,
            espacio=espacio,
            profesor=profesor
        )

        return JsonResponse({'message': f'Horario para "{actividad.nombre}" creado con éxito.'}, status=200)

    except ActividadCAD.DoesNotExist:
        return JsonResponse({'message': 'La actividad seleccionada no existe.'}, status=404)
    except Exception as e:
        return JsonResponse({'message': f'Error del servidor al crear horario: {str(e)}'}, status=500)

# ==============================================================================
# VISTAS DE EDICIÓN PARA USUARIOS CADI (NUEVAS)
# ==============================================================================

class CADIRequiredMixin(UserPassesTestMixin):
    """Mixin para verificar que el usuario sea CADI"""
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.es_colaborador()

class ActividadCADUpdateView(CADIRequiredMixin, UpdateView):
    """Vista para editar actividades CAD existentes"""
    model = ActividadCAD
    template_name = 'cad/editar_actividad.html'
    fields = ['nombre', 'tipo', 'descripcion', 'imagen_url']
    success_url = reverse_lazy('cad:lista_edicion_actividades')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['ACTIVIDAD_TIPO_CHOICES'] = TIPO_ACTIVIDAD_CHOICES
        return context

class HorarioCADUpdateView(CADIRequiredMixin, UpdateView):
    """Vista para editar horarios CAD existentes"""
    model = HorarioActividadCAD
    template_name = 'cad/editar_horario.html'
    fields = ['dia', 'horario', 'espacio', 'profesor']
    success_url = reverse_lazy('cad:lista_edicion_actividades')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['DIA_CHOICES'] = DIA_CHOICES
        return context

@login_required
def lista_edicion_actividades(request):
    """
    Lista todas las actividades CAD para edición (solo para usuarios CADI)
    """
    if not request.user.es_colaborador():
        messages.error(request, "No tienes permisos para acceder a esta página.")
        return redirect('cad:lista_actividades')

    actividades = ActividadCAD.objects.all().prefetch_related('horarios')
    contexto = {
        'actividades': actividades,
    }
    return render(request, 'cad/lista_edicion_actividades.html', contexto)

@login_required
@require_http_methods(["POST"])
def eliminar_horario(request, horario_id):
    """
    Elimina un horario específico (solo para usuarios CADI)
    """
    if not request.user.es_colaborador():
        return JsonResponse({'success': False, 'message': 'No tienes permisos para esta acción.'}, status=403)

    try:
        horario = get_object_or_404(HorarioActividadCAD, pk=horario_id)
        actividad_nombre = horario.actividad.nombre
        horario.delete()
        return JsonResponse({'success': True, 'message': f'Horario eliminado exitosamente de {actividad_nombre}.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al eliminar horario: {str(e)}'}, status=500)

@login_required
@require_http_methods(["POST"])
def eliminar_actividad(request, actividad_id):
    """
    Elimina una actividad y todos sus horarios (solo para usuarios CADI)
    """
    if not request.user.es_colaborador():
        return JsonResponse({'success': False, 'message': 'No tienes permisos para esta acción.'}, status=403)

    try:
        actividad = get_object_or_404(ActividadCAD, pk=actividad_id)
        actividad_nombre = actividad.nombre
        actividad.delete()
        return JsonResponse({'success': True, 'message': f'Actividad "{actividad_nombre}" eliminada exitosamente.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al eliminar actividad: {str(e)}'}, status=500)