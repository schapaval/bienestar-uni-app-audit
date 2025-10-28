from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ActividadPSU, InscripcionActividad
import json
from datetime import date

@login_required
def inscribir_actividad(request, actividad_id):
    """Vista para que un estudiante se inscriba a una actividad PSU"""
    actividad = get_object_or_404(ActividadPSU, id=actividad_id)

    # Verificar si la actividad permite inscripción directa
    if not actividad.inscripcion_directa:
        messages.error(request, 'Esta actividad no permite inscripción directa. Por favor contacta al coordinador.')
        return redirect('psu:detalle_actividad', actividad_id=actividad_id)

    # Verificar si ya está inscrito
    if InscripcionActividad.objects.filter(estudiante=request.user, actividad=actividad).exists():
        messages.warning(request, 'Ya estás inscrito en esta actividad.')
        return redirect('psu:detalle_actividad', actividad_id=actividad_id)

    # Verificar cupos disponibles
    if not actividad.tiene_cupos:
        messages.error(request, 'Lo sentimos, no hay cupos disponibles para esta actividad.')
        return redirect('psu:detalle_actividad', actividad_id=actividad_id)

    # Crear la inscripción
    InscripcionActividad.objects.create(
        estudiante=request.user,
        actividad=actividad
    )

    messages.success(request, f'¡Te has inscrito exitosamente a {actividad.nombre_actividad}!')


    
    return redirect('psu:detalle_actividad', actividad_id=actividad_id)

@login_required
def cancelar_inscripcion(request, actividad_id):
    """Vista para que un estudiante cancele su inscripción a una actividad PSU"""
    actividad = get_object_or_404(ActividadPSU, id=actividad_id)

    try:
        inscripcion = InscripcionActividad.objects.get(
            estudiante=request.user,
            actividad=actividad
        )
        inscripcion.delete()
        messages.success(request, f'Has cancelado tu inscripción a {actividad.nombre_actividad}.')
    except InscripcionActividad.DoesNotExist:
        messages.error(request, 'No estabas inscrito en esta actividad.')

    return redirect('psu:detalle_actividad', actividad_id=actividad_id)

def ver_inscritos(request, actividad_id):
    """Vista para que coordinadores vean la lista de inscritos (solo staff)"""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para ver esta información.')
        return redirect('psu:lista_actividades')

    actividad = get_object_or_404(ActividadPSU, id=actividad_id)
    inscritos = InscripcionActividad.objects.filter(actividad=actividad).select_related('estudiante')

    return render(request, 'psu/inscritos.html', {
        'actividad': actividad,
        'inscritos': inscritos
    })

# Función de utilidad para generar respuestas JSON
def json_response(data, status=200):
    return JsonResponse(data, status=status)

# -------------------------------------------------------------
# VISTAS DE USUARIO FINAL (Listado y Detalle - Originales)
# -------------------------------------------------------------

# psu/views.py - Actualizar lista_actividades
def lista_actividades(request):
    """
    Muestra la lista de actividades PSU, separando las próximas de las pasadas.
    """
    hoy = timezone.localdate()

    try:
        # Actividades que aún no han pasado (hoy o en el futuro)
        proximas_actividades = ActividadPSU.objects.filter(fecha__gte=hoy).order_by('fecha')

        # Actividades que ya pasaron
        pasadas_actividades = ActividadPSU.objects.filter(fecha__lt=hoy).order_by('-fecha')

        # Debug: Verificar que las actividades tengan ID
        print("Próximas actividades:", [(a.id, a.nombre_actividad) for a in proximas_actividades])
        print("Pasadas actividades:", [(a.id, a.nombre_actividad) for a in pasadas_actividades])

    except Exception as e:
        print(f"Error en lista_actividades: {e}")
        # En caso de error, devolver listas vacías
        proximas_actividades = ActividadPSU.objects.none()
        pasadas_actividades = ActividadPSU.objects.none()

    contexto = {
        'proximas': proximas_actividades,
        'pasadas': pasadas_actividades,
    }

    return render(request, 'psu/index.html', contexto)

# psu/views.py - Actualizar detalle_actividad
def detalle_actividad(request, actividad_id):
    """
    Muestra los detalles de una actividad PSU específica.
    """
    actividad = get_object_or_404(ActividadPSU, pk=actividad_id)

    # Verificar si el usuario actual está inscrito (si está autenticado)
    user_inscrito = False
    if request.user.is_authenticated and request.user.tipo_usuario == 'estudiante':
        user_inscrito = InscripcionActividad.objects.filter(
            estudiante=request.user,
            actividad=actividad
        ).exists()

    contexto = {
        'actividad': actividad,
        'user_inscrito': user_inscrito,  # Nuevo contexto
    }

    return render(request, 'psu/detalle.html', contexto)

# -------------------------------------------------------------
# NUEVA VISTA: PANEL DE GESTIÓN (Actividad Manager)
# -------------------------------------------------------------

@csrf_exempt
def actividad_manager_view(request):
    """
    Panel de gestión para crear actividades PSU.
    Maneja la visualización (GET) y la creación (POST) de ActividadPSU.
    """
    if request.method == 'GET':
        # Simplemente renderiza la plantilla de gestión
        return render(request, 'psu/actividad_manager.html')

    elif request.method == 'POST':
        # Procesar la creación de una nueva actividad (Acción: create_actividad_psu)

        action = request.POST.get('action')
        if action != 'create_actividad_psu':
            return json_response({'message': 'Acción no válida.'}, status=400)

        # 1. Recolección y Validación de Datos
        try:
            nombre_actividad = request.POST['nombre_actividad']
            fecha_str = request.POST['fecha']
            descripcion = request.POST['descripcion']
            nombre_coordinador = request.POST['nombre_coordinador']
            email_coordinador = request.POST['email_coordinador']
            # Usa .get() para la URL de la imagen
            imagen_url = request.POST.get('imagen_url', ActividadPSU._meta.get_field('imagen_url').default)

            # Procesar campos de inscripción directa
            inscripcion_directa = request.POST.get('inscripcion_directa') == 'on'  # Checkbox devuelve 'on' cuando está marcado
            cupo_maximo = request.POST.get('cupo_maximo', 0)  # Valor por defecto 0

            # Convertir cupo_maximo a entero
            try:
                cupo_maximo = int(cupo_maximo)
            except (ValueError, TypeError):
                cupo_maximo = 0

            # Conversión y validación del formato de la fecha
            try:
                actividad_date = date.fromisoformat(fecha_str)
            except ValueError:
                return json_response({'message': 'Formato de fecha no válido (debe ser YYYY-MM-DD).',
                                      'errors': {'fecha': ['Formato de fecha incorrecto.']}}, status=400)

            # 2. Validación de longitud
            if len(nombre_actividad) > 150:
                return json_response({'message': 'El nombre de la actividad es demasiado largo.',
                                      'errors': {'nombre_actividad': ['Máximo 150 caracteres.']}}, status=400)

            # 3. Validación adicional para cupos
            if inscripcion_directa and cupo_maximo < 0:
                return json_response({'message': 'El cupo máximo no puede ser negativo.',
                                      'errors': {'cupo_maximo': ['El cupo debe ser 0 o mayor.']}}, status=400)

            # 4. Creación de la instancia del modelo
            nueva_actividad = ActividadPSU.objects.create(
                nombre_actividad=nombre_actividad,
                fecha=actividad_date,
                descripcion=descripcion,
                nombre_coordinador=nombre_coordinador,
                email_coordinador=email_coordinador,
                imagen_url=imagen_url,
                inscripcion_directa=inscripcion_directa,
                cupo_maximo=cupo_maximo,
            )

            mensaje = f'Actividad "{nombre_actividad}" creada con éxito.'
            if inscripcion_directa:
                if cupo_maximo == 0:
                    mensaje += ' Inscripción directa habilitada (sin límite de cupos).'
                else:
                    mensaje += f' Inscripción directa habilitada con {cupo_maximo} cupos.'

            return json_response({'message': mensaje}, status=201)

        except KeyError as e:
            # Manejo de campos faltantes (si el usuario elimina el atributo 'required')
            return json_response({'message': f'Error: El campo "{e.args[0].replace("_", " ").title()}" es obligatorio y falta.',
                                  'errors': {'general': ['Faltan datos obligatorios.']}}, status=400)
        except Exception as e:
            # Manejo de otros errores inesperados (ej. error de base de datos)
            return json_response({'message': f'Error inesperado del servidor: {str(e)}',
                                  'errors': {'general': [str(e)]}}, status=500)

    # Si llega otro método HTTP
    return json_response({'message': 'Método no permitido.'}, status=405)