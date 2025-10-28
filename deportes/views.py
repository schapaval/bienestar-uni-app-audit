# deportes/views.py

from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.db import IntegrityError # Importamos para un mejor manejo de errores

from .models import Deporte, HorarioDeporte, InscripcionDeporte


def inicio(request):
    # 1. Consulta la DB para obtener deportes individuales
    deportes_individuales = Deporte.objects.filter(es_conjunto=False).order_by('nombre')

    # 2. Consulta la DB para obtener deportes de conjunto
    deportes_conjunto = Deporte.objects.filter(es_conjunto=True).order_by('nombre')

    # 3. Empaqueta los datos en un diccionario (contexto)
    contexto = {
        'individuales': deportes_individuales,
        'conjunto': deportes_conjunto,
    }

    # Pasa el contexto al template
    return render(request, 'deportes/index.html', contexto)

def detalle_deporte(request, deporte_id):
    """
    Muestra los detalles de un deporte y sus horarios asociados,
    e indica si el usuario ya está inscrito en alguno.
    """
    # 1. Obtiene el objeto Deporte
    deporte = get_object_or_404(Deporte, pk=deporte_id)

    # 2. Obtiene todos los horarios asociados a ese deporte.
    horarios = deporte.horarios.all()

    horarios_inscritos_ids = []

    # 3. Si el usuario está autenticado, busca sus inscripciones
    if request.user.is_authenticated:
        # Busca todas las inscripciones del usuario que coincidan con estos horarios
        inscripciones_usuario = InscripcionDeporte.objects.filter(
            estudiante=request.user,
            horario__in=horarios
        )
        # Crea una lista de IDs de los horarios ya inscritos
        # ESTO RETORNA UNA LISTA DE ENTEROS (IDS)
        horarios_inscritos_ids = [inscripcion.horario_id for inscripcion in inscripciones_usuario]


    # 4. Prepara el contexto
    contexto = {
        'deporte': deporte,
        'horarios': horarios,
        'horarios_inscritos_ids': horarios_inscritos_ids, # Pasamos los IDs al template
    }

    # Pasa el contexto al nuevo template de detalle
    return render(request, 'deportes/detalle.html', contexto)

@login_required
@require_http_methods(["POST"]) # Solo aceptamos solicitudes POST
def inscribir_horario(request, horario_id):
    """
    Permite a un usuario autenticado inscribirse en un horario específico.
    """
    horario = get_object_or_404(HorarioDeporte, pk=horario_id)
    estudiante = request.user

    try:
        # Intentar crear la inscripción. Django lanza IntegrityError si ya existe.
        InscripcionDeporte.objects.create(
            estudiante=estudiante,
            horario=horario,
            estado='Activa' # Asignamos el estado inicial
        )
        messages.success(request, f'¡Inscripción exitosa en {horario.deporte.nombre} ({horario.dia}, {horario.horario})!')


    except IntegrityError:
        # El usuario ya está inscrito
        messages.warning(request, f'Ya estás inscrito en este horario: {horario.deporte.nombre}. Revisa tu perfil.')

    except Exception as e:
        messages.error(request, f'Ocurrió un error al intentar inscribirte: {e}')

    # Redirige de vuelta a la página de detalle del deporte
    # Asume que 'detalle_deporte' es el nombre de tu URL
    return redirect('detalle_deporte', deporte_id=horario.deporte.pk)


