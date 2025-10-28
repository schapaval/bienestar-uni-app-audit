# calendario/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta, date
import json

from .models import EventoPersonal, ConfiguracionCalendario
from deportes.models import InscripcionDeporte
from psicologia.models import CupoCita
from psu.models import InscripcionActividad
from cad.models import InscripcionCAD

@login_required
def calendario_principal(request, vista='mes', año=None, mes=None, dia=None):
    """
    Vista principal del calendario con diferentes vistas
    """
    # Obtener o crear configuración del usuario
    config, created = ConfiguracionCalendario.objects.get_or_create(usuario=request.user)

    # Usar vista por defecto si no se especifica
    if vista not in ['mes', 'semana', 'dia', 'agenda']:
        vista = config.vista_por_defecto

    # Fechas actuales
    hoy = timezone.now().date()

    # Determinar fechas según la vista
    if vista == 'mes':
        if año and mes:
            fecha_referencia = date(int(año), int(mes), 1)
        else:
            fecha_referencia = hoy.replace(day=1)
    elif vista == 'semana':
        if año and mes and dia:
            fecha_referencia = date(int(año), int(mes), int(dia))
        else:
            fecha_referencia = hoy - timedelta(days=hoy.weekday())
    elif vista == 'dia':
        if año and mes and dia:
            fecha_referencia = date(int(año), int(mes), int(dia))
        else:
            fecha_referencia = hoy
    else:  # agenda
        fecha_referencia = hoy

    # Obtener eventos según filtros
    eventos = obtener_eventos_usuario(request.user, config, fecha_referencia, vista)

    context = {
        'vista_actual': vista,
        'fecha_referencia': fecha_referencia,
        'hoy': hoy,
        'eventos': eventos,
        'config': config,
        'filtros_activos': obtener_filtros_activos(config),
    }

    return render(request, 'calendario/calendario_principal.html', context)

@login_required
def obtener_eventos_json(request):
    """
    Endpoint para obtener eventos en formato JSON (para FullCalendar) - CON DEBUG
    """
    config = get_object_or_404(ConfiguracionCalendario, usuario=request.user)

    # DEBUG: Mostrar filtros actuales
    print("=== DEBUG FILTROS ===")
    print(f"Usuario: {request.user.username}")
    print(f"Deportes: {config.mostrar_deportes}")
    print(f"Psicología: {config.mostrar_psicologia}")
    print(f"PSU: {config.mostrar_psu}")
    print(f"CAD: {config.mostrar_cad}")
    print(f"Personales: {config.mostrar_personales}")
    print("=====================")

    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    try:
        start_date = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return JsonResponse({'error': 'Fechas inválidas'}, status=400)

    # Usar la función que aplica filtros
    eventos = obtener_eventos_usuario_json(request.user, config, start_date, end_date)

    # DEBUG: Mostrar eventos filtrados
    print(f"Eventos encontrados: {len(eventos)}")
    for evento in eventos:
        print(f"- {evento['title']} ({evento['type']})")

    return JsonResponse(eventos, safe=False)

def obtener_eventos_usuario(usuario, config, fecha_referencia, vista):
    """
    Obtiene todos los eventos del usuario según sus filtros
    """
    eventos = []

    # Eventos personales
    if config.mostrar_personales:
        eventos_personales = EventoPersonal.objects.filter(estudiante=usuario)
        for evento in eventos_personales:
            # Determinar el formato de fecha/hora según si es todo el día o no
            if evento.todo_el_dia or not evento.hora_inicio:
                # Evento de todo el día
                start = evento.fecha_inicio.isoformat()
                end = (evento.fecha_fin or evento.fecha_inicio).isoformat()
                all_day = True
            else:
                # Evento con hora específica
                start_datetime = datetime.combine(evento.fecha_inicio, evento.hora_inicio)
                start = start_datetime.isoformat()

                if evento.hora_fin:
                    end_datetime = datetime.combine(
                        evento.fecha_fin or evento.fecha_inicio,
                        evento.hora_fin
                    )
                    end = end_datetime.isoformat()
                else:
                    # Si no hay hora fin, usar fecha inicio + 1 hora
                    end_datetime = datetime.combine(evento.fecha_inicio, evento.hora_inicio) + timedelta(hours=1)
                    end = end_datetime.isoformat()
                all_day = False

            eventos.append({
                'id': f"personal_{evento.id}",
                'title': evento.titulo,
                'start': start,
                'end': end,
                'color': evento.color_evento,
                'type': 'personal',
                'description': evento.descripcion,
                'allDay': all_day,
                'extendedProps': {
                    'tipo': 'personal',
                    'prioridad': evento.prioridad,
                    'tipo_evento': evento.tipo,
                    'hora_inicio': evento.hora_inicio.isoformat() if evento.hora_inicio else None,
                    'hora_fin': evento.hora_fin.isoformat() if evento.hora_fin else None,
                }
            })

    # Actividades deportivas
    if config.mostrar_deportes:
        inscripciones_deportes = InscripcionDeporte.objects.filter(estudiante=usuario)
        for inscripcion in inscripciones_deportes:
            # Convertir horario deportivo a eventos
            eventos.extend(convertir_horario_a_eventos(
                inscripcion.horario,
                'deporte',
                '#5454e9',  # Azul ICESI
                f"Deporte: {inscripcion.horario.deporte.nombre}"
            ))

    # Citas psicológicas
    if config.mostrar_psicologia:
        citas = CupoCita.objects.filter(estudiante=usuario, reservado=True)
        for cita in citas:
            eventos.append({
                'id': f"psicologia_{cita.id}",
                'title': f"Cita Psicológica - {cita.psicologo.usuario.get_full_name()}",
                'start': f"{cita.dia.isoformat()}T{cita.horario}",
                'color': '#ec4899',  # Rosa
                'type': 'psicologia',
                'extendedProps': {
                    'tipo': 'psicologia',
                    'psicologo': cita.psicologo.usuario.get_full_name(),
                    'especialidad': cita.psicologo.especialidad,
                }
            })

    # Actividades PSU
    if config.mostrar_psu:
        actividades_psu = InscripcionActividad.objects.filter(estudiante=usuario)
        for actividad in actividades_psu:
            eventos.append({
                'id': f"psu_{actividad.id}",
                'title': f"PSU: {actividad.actividad.nombre_actividad}",
                'start': actividad.actividad.fecha.isoformat(),
                'color': '#e9683b',  # Naranja ICESI
                'type': 'psu',
                'allDay': True,
                'extendedProps': {
                    'tipo': 'psu',
                    'coordinador': actividad.actividad.nombre_coordinador,
                }
            })

    # Actividades CAD
    if config.mostrar_cad:
        actividades_cad = InscripcionCAD.objects.filter(estudiante=usuario)
        for actividad in actividades_cad:
            eventos.extend(convertir_horario_a_eventos(
                actividad.horario,
                'cad',
                '#865cf0',  # Morado ICESI
                f"CAD: {actividad.horario.actividad.nombre}"
            ))

    return eventos

def obtener_eventos_usuario_json(usuario, config, start_date, end_date):
    """
    Versión JSON para FullCalendar - COMPLETAMENTE NUEVA
    Obtiene eventos filtrados por fecha Y por tipo según la configuración
    """
    eventos = []

    # Eventos personales - FILTRADOS POR FECHA
    if config.mostrar_personales:
        eventos_personales = EventoPersonal.objects.filter(
            estudiante=usuario,
            fecha_inicio__lte=end_date,
            fecha_fin__gte=start_date
        )
        for evento in eventos_personales:
            # Determinar el formato de fecha/hora según si es todo el día o no
            if evento.todo_el_dia or not evento.hora_inicio:
                # Evento de todo el día
                start = evento.fecha_inicio.isoformat()
                end = (evento.fecha_fin or evento.fecha_inicio).isoformat()
                all_day = True
            else:
                # Evento con hora específica
                start_datetime = datetime.combine(evento.fecha_inicio, evento.hora_inicio)
                start = start_datetime.isoformat()

                if evento.hora_fin:
                    end_datetime = datetime.combine(
                        evento.fecha_fin or evento.fecha_inicio,
                        evento.hora_fin
                    )
                    end = end_datetime.isoformat()
                else:
                    # Si no hay hora fin, usar fecha inicio + 1 hora
                    end_datetime = datetime.combine(evento.fecha_inicio, evento.hora_inicio) + timedelta(hours=1)
                    end = end_datetime.isoformat()
                all_day = False

            eventos.append({
                'id': f"personal_{evento.id}",
                'title': evento.titulo,
                'start': start,
                'end': end,
                'color': evento.color_evento,
                'type': 'personal',
                'description': evento.descripcion,
                'allDay': all_day,
                'extendedProps': {
                    'tipo': 'personal',
                    'prioridad': evento.prioridad,
                    'tipo_evento': evento.tipo,
                    'hora_inicio': evento.hora_inicio.isoformat() if evento.hora_inicio else None,
                    'hora_fin': evento.hora_fin.isoformat() if evento.hora_fin else None,
                }
            })

    # Actividades deportivas - FILTRADAS POR FECHA
    if config.mostrar_deportes:
        inscripciones_deportes = InscripcionDeporte.objects.filter(estudiante=usuario)
        for inscripcion in inscripciones_deportes:
            # Convertir horario deportivo a eventos FILTRADOS
            eventos.extend(convertir_horario_a_eventos_filtrado(
                inscripcion.horario,
                'deporte',
                '#5454e9',  # Azul ICESI
                f"Deporte: {inscripcion.horario.deporte.nombre}",
                start_date,
                end_date
            ))

    # Citas psicológicas - FILTRADAS POR FECHA
    if config.mostrar_psicologia:
        citas = CupoCita.objects.filter(
            estudiante=usuario,
            reservado=True,
            dia__range=[start_date.date(), end_date.date()]
        )
        for cita in citas:
            eventos.append({
                'id': f"psicologia_{cita.id}",
                'title': f"Cita Psicológica - {cita.psicologo.usuario.get_full_name()}",
                'start': f"{cita.dia.isoformat()}T{cita.horario}",
                'color': '#ec4899',  # Rosa
                'type': 'psicologia',
                'extendedProps': {
                    'tipo': 'psicologia',
                    'psicologo': cita.psicologo.usuario.get_full_name(),
                    'especialidad': cita.psicologo.especialidad,
                }
            })

    # Actividades PSU - FILTRADAS POR FECHA
    if config.mostrar_psu:
        actividades_psu = InscripcionActividad.objects.filter(
            estudiante=usuario,
            actividad__fecha__range=[start_date.date(), end_date.date()]
        )
        for actividad in actividades_psu:
            eventos.append({
                'id': f"psu_{actividad.id}",
                'title': f"PSU: {actividad.actividad.nombre_actividad}",
                'start': actividad.actividad.fecha.isoformat(),
                'color': '#e9683b',  # Naranja ICESI
                'type': 'psu',
                'allDay': True,
                'extendedProps': {
                    'tipo': 'psu',
                    'coordinador': actividad.actividad.nombre_coordinador,
                }
            })

    # Actividades CAD - FILTRADAS POR FECHA
    if config.mostrar_cad:
        actividades_cad = InscripcionCAD.objects.filter(estudiante=usuario)
        for actividad in actividades_cad:
            eventos.extend(convertir_horario_a_eventos_filtrado(
                actividad.horario,
                'cad',
                '#865cf0',  # Morado ICESI
                f"CAD: {actividad.horario.actividad.nombre}",
                start_date,
                end_date
            ))

    return eventos

def convertir_horario_a_eventos_filtrado(horario, tipo, color, titulo_base, start_date, end_date):
    """
    Convierte horarios recurrentes filtrando SOLO por el rango de fechas solicitado
    """
    eventos = []
    dias_semana = {
        'Lunes': 0, 'Martes': 1, 'Miércoles': 2, 'Jueves': 3,
        'Viernes': 4, 'Sábado': 5, 'Domingo': 6,
        'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
        'Friday': 4, 'Saturday': 5, 'Sunday': 6
    }

    # Obtener el nombre del campo del día
    nombre_dia = None
    for field_name in ['dia_semana', 'dia', 'day']:
        if hasattr(horario, field_name):
            nombre_dia = getattr(horario, field_name)
            break

    if not nombre_dia:
        return eventos  # No hay información de día

    dia_numero = dias_semana.get(nombre_dia)
    if dia_numero is None:
        return eventos  # Día no reconocido

    # Obtener horas de inicio y fin
    hora_inicio = getattr(horario, 'hora_inicio', None)
    hora_fin = getattr(horario, 'hora_fin', None)

    # Convertir a objetos date para iterar
    start_date_obj = start_date.date() if hasattr(start_date, 'date') else start_date
    end_date_obj = end_date.date() if hasattr(end_date, 'date') else end_date

    # Iterar solo por el rango de fechas solicitado
    current_date = start_date_obj
    while current_date <= end_date_obj:
        # Verificar si este día corresponde al día de la semana del horario
        if current_date.weekday() == dia_numero:
            # Determinar si es evento de todo el día o con horario específico
            if hora_inicio and hora_fin:
                # Evento con horario específico
                start_datetime = f"{current_date.isoformat()}T{hora_inicio}"
                end_datetime = f"{current_date.isoformat()}T{hora_fin}"
                all_day = False
            else:
                # Evento de todo el día
                start_datetime = current_date.isoformat()
                end_datetime = current_date.isoformat()
                all_day = True

            # Crear evento
            eventos.append({
                'id': f"{tipo}_{horario.id}_{current_date.isoformat()}",
                'title': titulo_base,
                'start': start_datetime,
                'end': end_datetime,
                'color': color,
                'type': tipo,
                'allDay': all_day,
                'extendedProps': {
                    'tipo': tipo,
                    'lugar': getattr(horario, 'lugar', getattr(horario, 'espacio', 'No especificado')),
                    'instructor': getattr(horario, 'profesor', getattr(horario, 'instructor', 'No especificado')),
                }
            })

        # Pasar al siguiente día
        current_date += timedelta(days=1)

    return eventos

@login_required
def actualizar_filtros_rapido(request):
    """
    Vista para actualizar filtros rápidamente via AJAX - CON DEBUG
    """
    if request.method == 'POST':
        config = get_object_or_404(ConfiguracionCalendario, usuario=request.user)

        # DEBUG
        print("=== ACTUALIZANDO FILTROS ===")
        print(f"Usuario: {request.user.username}")
        print(f"Deportes antes: {config.mostrar_deportes}")
        print(f"Psicología antes: {config.mostrar_psicologia}")

        # Actualizar solo los filtros
        config.mostrar_deportes = 'mostrar_deportes' in request.POST
        config.mostrar_psicologia = 'mostrar_psicologia' in request.POST
        config.mostrar_psu = 'mostrar_psu' in request.POST
        config.mostrar_cad = 'mostrar_cad' in request.POST
        config.mostrar_personales = 'mostrar_personales' in request.POST
        config.save()

        # DEBUG después
        print(f"Deportes después: {config.mostrar_deportes}")
        print(f"Psicología después: {config.mostrar_psicologia}")
        print("============================")

        return JsonResponse({'status': 'success', 'message': 'Filtros actualizados'})

    return JsonResponse({'status': 'error', 'message': 'Método no permitido'}, status=405)

@login_required
def obtener_eventos_json(request):
    """
    Endpoint para obtener eventos en formato JSON (para FullCalendar) - CORREGIDA
    """
    config = get_object_or_404(ConfiguracionCalendario, usuario=request.user)

    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    try:
        start_date = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return JsonResponse({'error': 'Fechas inválidas'}, status=400)

    # Usar la NUEVA función que aplica filtros por fecha y tipo
    eventos = obtener_eventos_usuario_json(request.user, config, start_date, end_date)

    return JsonResponse(eventos, safe=False)

def convertir_horario_a_eventos(horario, tipo, color, titulo_base):
    """
    Convierte un horario recurrente en eventos individuales de forma segura
    """
    eventos = []
    dias_semana = {
        'Lunes': 0, 'Martes': 1, 'Miércoles': 2, 'Jueves': 3,
        'Viernes': 4, 'Sábado': 5, 'Domingo': 6,
        'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
        'Friday': 4, 'Saturday': 5, 'Sunday': 6
    }

    # Obtener el nombre del campo del día (puede variar entre apps)
    nombre_dia = None
    for field_name in ['dia_semana', 'dia', 'day']:
        if hasattr(horario, field_name):
            nombre_dia = getattr(horario, field_name)
            break

    if not nombre_dia:
        return eventos  # No hay información de día, retornar lista vacía

    dia_numero = dias_semana.get(nombre_dia)
    if dia_numero is None:
        return eventos  # Día no reconocido

    # Obtener horas de inicio y fin
    hora_inicio = getattr(horario, 'hora_inicio', None)
    hora_fin = getattr(horario, 'hora_fin', None)

    # Para simplificar, creamos eventos para las próximas 8 semanas
    for semana in range(8):
        fecha_base = timezone.now().date() + timedelta(weeks=semana)

        # Encontrar el próximo día de la semana correspondiente
        dias_diferencia = (dia_numero - fecha_base.weekday()) % 7
        fecha_evento = fecha_base + timedelta(days=dias_diferencia)

        # Determinar si es evento de todo el día o con horario específico
        if hora_inicio and hora_fin:
            # Evento con horario específico
            start_datetime = f"{fecha_evento.isoformat()}T{hora_inicio}"
            end_datetime = f"{fecha_evento.isoformat()}T{hora_fin}"
            all_day = False
        else:
            # Evento de todo el día
            start_datetime = fecha_evento.isoformat()
            end_datetime = fecha_evento.isoformat()
            all_day = True

        # Crear evento
        eventos.append({
            'id': f"{tipo}_{horario.id}_s{semana}",
            'title': titulo_base,
            'start': start_datetime,
            'end': end_datetime,
            'color': color,
            'type': tipo,
            'allDay': all_day,
            'extendedProps': {
                'tipo': tipo,
                'lugar': getattr(horario, 'lugar', getattr(horario, 'espacio', 'No especificado')),
                'instructor': getattr(horario, 'profesor', getattr(horario, 'instructor', 'No especificado')),
            }
        })

    return eventos

def obtener_filtros_activos(config):
    """
    Retorna los filtros actualmente activos
    """
    return {
        'deportes': config.mostrar_deportes,
        'psicologia': config.mostrar_psicologia,
        'psu': config.mostrar_psu,
        'cad': config.mostrar_cad,
        'personales': config.mostrar_personales,
    }

# Vistas CRUD para eventos personales

class CrearEventoPersonal(CreateView):
    model = EventoPersonal
    template_name = 'calendario/crear_editar_evento.html'
    fields = [
        'titulo', 'descripcion', 'tipo', 'prioridad',
        'fecha_inicio', 'fecha_fin', 'hora_inicio', 'hora_fin',
        'todo_el_dia', 'repeticion'
    ]

    def form_valid(self, form):
        form.instance.estudiante = self.request.user

        # Debug: mostrar datos del formulario
        print("Creando evento - Datos del formulario:")
        print(f"Todo el día: {form.cleaned_data.get('todo_el_dia')}")
        print(f"Hora inicio: {form.cleaned_data.get('hora_inicio')}")
        print(f"Hora fin: {form.cleaned_data.get('hora_fin')}")

        # Si es evento de todo el día, limpiar las horas
        if form.cleaned_data.get('todo_el_dia'):
            form.instance.hora_inicio = None
            form.instance.hora_fin = None
            print("Evento marcado como todo el día - horas limpiadas")
        else:
            print(f"Horas guardadas: {form.cleaned_data.get('hora_inicio')} - {form.cleaned_data.get('hora_fin')}")

        # Si no hay fecha fin, usar fecha inicio
        if not form.cleaned_data.get('fecha_fin'):
            form.instance.fecha_fin = form.cleaned_data.get('fecha_inicio')

        response = super().form_valid(form)
        messages.success(self.request, f'Evento "{form.instance.titulo}" creado exitosamente')
        return response

    def get_success_url(self):
        # Redirigir explícitamente al calendario principal
        return reverse_lazy('calendario:calendario_principal')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        # Agregar clases CSS a los campos
        for field_name, field in form.fields.items():
            field.widget.attrs.update({
                'class': 'form-control',
                'placeholder': f'Ingrese {field.label.lower()}'
            })

            # Tipo específico para campos de fecha/hora
            if 'fecha' in field_name:
                field.widget.attrs.update({'type': 'date'})
            elif 'hora' in field_name:
                field.widget.attrs.update({'type': 'time'})

        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['editing'] = False
        return context

class EditarEventoPersonal(UpdateView):
    model = EventoPersonal
    template_name = 'calendario/crear_editar_evento.html'
    fields = [
        'titulo', 'descripcion', 'tipo', 'prioridad',
        'fecha_inicio', 'fecha_fin', 'hora_inicio', 'hora_fin',
        'todo_el_dia', 'repeticion'
    ]

    def get_queryset(self):
        return EventoPersonal.objects.filter(estudiante=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        # Agregar clases CSS a todos los campos
        for field_name, field in form.fields.items():
            field.widget.attrs.update({
                'class': 'form-control',
                'placeholder': f'Ingrese {field.label.lower()}'
            })

            # Tipo específico para campos de fecha/hora
            if 'fecha' in field_name:
                field.widget.attrs.update({'type': 'date'})
            elif 'hora' in field_name:
                field.widget.attrs.update({'type': 'time'})

        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['editing'] = True
        return context

    def form_valid(self, form):
        # Debug: mostrar datos del formulario
        print("Editando evento - Datos del formulario:")
        print(f"Todo el día: {form.cleaned_data.get('todo_el_dia')}")
        print(f"Hora inicio: {form.cleaned_data.get('hora_inicio')}")
        print(f"Hora fin: {form.cleaned_data.get('hora_fin')}")

        # Si es evento de todo el día, limpiar las horas
        if form.cleaned_data.get('todo_el_dia'):
            form.instance.hora_inicio = None
            form.instance.hora_fin = None
            print("Evento marcado como todo el día - horas limpiadas")
        else:
            print(f"Horas guardadas: {form.cleaned_data.get('hora_inicio')} - {form.cleaned_data.get('hora_fin')}")

        # Si no hay fecha fin, usar fecha inicio
        if not form.cleaned_data.get('fecha_fin'):
            form.instance.fecha_fin = form.cleaned_data.get('fecha_inicio')

        response = super().form_valid(form)
        messages.success(self.request, f'Evento "{form.instance.titulo}" actualizado exitosamente')
        return response

    def get_success_url(self):
        # Redirigir explícitamente al calendario principal
        return reverse_lazy('calendario:calendario_principal')

class EliminarEventoPersonal(DeleteView):
    model = EventoPersonal
    template_name = 'calendario/eliminar_evento.html'

    def get_queryset(self):
        return EventoPersonal.objects.filter(estudiante=self.request.user)

    def get_success_url(self):
        messages.success(self.request, 'Evento eliminado exitosamente')
        return reverse_lazy('calendario:calendario_principal')

@login_required
def configuracion_calendario(request):
    """
    Vista para configurar preferencias del calendario
    """
    config = get_object_or_404(ConfiguracionCalendario, usuario=request.user)

    if request.method == 'POST':
        # Actualizar configuración
        config.vista_por_defecto = request.POST.get('vista_por_defecto', 'mes')
        config.mostrar_deportes = 'mostrar_deportes' in request.POST
        config.mostrar_psicologia = 'mostrar_psicologia' in request.POST
        config.mostrar_psu = 'mostrar_psu' in request.POST
        config.mostrar_cad = 'mostrar_cad' in request.POST
        config.mostrar_personales = 'mostrar_personales' in request.POST
        config.notificaciones_activas = 'notificaciones_activas' in request.POST
        config.save()

        messages.success(request, 'Configuración actualizada exitosamente')
        return redirect('calendario:configuracion')

    return render(request, 'calendario/configuracion.html', {'config': config})