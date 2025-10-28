# asistencia/views.py (al inicio del archivo)
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Q
from users.decorators import colaborador_required
from .models import RegistroAsistencia, QRCodeSession
from .forms import RegistroAsistenciaForm, BusquedaEstudianteForm, QRCodeSessionForm
from users.models import Usuario  # ← AGREGAR ESTA IMPORTACIÓN
import json

@login_required
@colaborador_required
def dashboard_asistencia(request):
    """Dashboard principal para gestión de asistencia - Versión mejorada"""
    hoy = timezone.now().date()

    # Estadísticas del día
    asistencias_hoy = RegistroAsistencia.objects.filter(
        fecha=hoy,
        registrado_por=request.user
    )

    # Estadísticas de actividades (para el widget)
    total_actividades = RegistroAsistencia.objects.filter(
        registrado_por=request.user
    ).values('actividad_tipo', 'actividad_id').distinct().count()

    # Actividad más activa recientemente
    actividad_mas_activa = RegistroAsistencia.objects.filter(
        registrado_por=request.user
    ).values('actividad_nombre').annotate(
        total=Count('id')
    ).order_by('-total').first()

    context = {
        'total_registros_hoy': asistencias_hoy.count(),
        'presentes_hoy': asistencias_hoy.filter(estado='presente').count(),
        'ausentes_hoy': asistencias_hoy.filter(estado='ausente').count(),
        'tardanzas_hoy': asistencias_hoy.filter(estado='tardanza').count(),
        'ultimas_asistencias': asistencias_hoy.select_related('estudiante').order_by('-hora_registro')[:5],
        'total_actividades': total_actividades,
        'actividad_mas_activa': actividad_mas_activa,
    }
    return render(request, 'asistencia/dashboard.html', context)

# asistencia/views.py (actualizar esta vista)
@login_required
@colaborador_required
def tomar_asistencia_manual(request):
    """Vista para tomar asistencia manualmente"""
    estudiante = None
    actividades = []
    perfil_estudiante = None

    if request.method == 'POST':
        form = BusquedaEstudianteForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            try:
                from users.models import Usuario
                estudiante = Usuario.objects.get(
                    username=username,
                    tipo_usuario='estudiante'
                )
                # Obtener el perfil del estudiante
                if hasattr(estudiante, 'estudianteperfil'):
                    perfil_estudiante = estudiante.estudianteperfil
                # Obtener actividades del estudiante
                actividades = obtener_actividades_estudiante(estudiante)
            except Usuario.DoesNotExist:
                form.add_error('username', 'No se encontró un estudiante con ese username')
    else:
        form = BusquedaEstudianteForm()

    context = {
        'form': form,
        'estudiante': estudiante,
        'actividades': actividades,
        'perfil_estudiante': perfil_estudiante,
    }
    return render(request, 'asistencia/tomar_manual.html', context)

@login_required
@colaborador_required
def registrar_estudiante(request, username):
    """Registrar asistencia para un estudiante específico"""
    # Usar Usuario en lugar de User
    estudiante = get_object_or_404(
        Usuario,  # ← CAMBIAR User por Usuario
        username=username,
        tipo_usuario='estudiante'
    )

    if request.method == 'POST':
        form = RegistroAsistenciaForm(request.POST)
        if form.is_valid():
            registro = form.save(commit=False)
            registro.estudiante = estudiante
            registro.registrado_por = request.user
            registro.hora_registro = timezone.now()
            registro.save()

            return redirect('asistencia:exito_registro', registro_id=registro.id)
    else:
        # Obtener actividades del estudiante para sugerencias
        actividades = obtener_actividades_estudiante(estudiante)
        form = RegistroAsistenciaForm(initial={
            'estudiante': estudiante,
            'actividad_nombre': actividades[0]['nombre'] if actividades else ''
        })

    context = {
        'estudiante': estudiante,
        'form': form,
        'actividades': obtener_actividades_estudiante(estudiante)
    }
    return render(request, 'asistencia/registrar_estudiante.html', context)

@login_required
@colaborador_required
def generar_qr_session(request):
    """Generar sesión QR para toma de asistencia"""
    if request.method == 'POST':
        form = QRCodeSessionForm(request.POST)
        if form.is_valid():
            qr_session = form.save(commit=False)
            qr_session.colaborador = request.user
            qr_session.save()

            return redirect('asistencia:mostrar_qr', session_id=qr_session.id)
    else:
        form = QRCodeSessionForm()

    return render(request, 'asistencia/generar_qr.html', {'form': form})

@login_required
@colaborador_required
def mostrar_qr(request, session_id):
    """Mostrar QR generado"""
    qr_session = get_object_or_404(QRCodeSession, id=session_id, colaborador=request.user)

    # Calcular duración en minutos para mostrar
    duracion_minutos = int((qr_session.expiracion - qr_session.fecha_creacion).total_seconds() / 60)

    context = {
        'qr_session': qr_session,
        'qr_url': request.build_absolute_uri(f'/asistencia/qr/{qr_session.codigo_qr}/'),
        'duracion_minutos': duracion_minutos,
    }
    return render(request, 'asistencia/mostrar_qr.html', context)

@login_required
def escanear_qr(request, qr_code):
    """Endpoint para escanear QR (accesible desde móviles)"""
    qr_session = get_object_or_404(
        QRCodeSession,
        codigo_qr=qr_code,
        activo=True,
        expiracion__gt=timezone.now()
    )

    if request.method == 'POST' and request.user.tipo_usuario == 'estudiante':
        # Registrar asistencia automáticamente
        actividad_nombre = obtener_nombre_actividad(qr_session.actividad_tipo, qr_session.actividad_id)

        registro, created = RegistroAsistencia.objects.get_or_create(
            estudiante=request.user,
            actividad_tipo=qr_session.actividad_tipo,
            actividad_id=qr_session.actividad_id,
            fecha=timezone.now().date(),
            defaults={
                'actividad_nombre': actividad_nombre,
                'estado': 'presente',
                'registrado_por': qr_session.colaborador,
                'hora_registro': timezone.now()
            }
        )

        # Si es una solicitud AJAX (desde JavaScript), devolver JSON
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Asistencia registrada exitosamente',
                'registro_id': registro.id,
                'created': created
            })
        else:
            # Si es una solicitud normal del navegador, redirigir a una página de éxito
            return redirect('asistencia:exito_qr', registro_id=registro.id)

    # Si es GET, mostrar la página de escaneo
    return render(request, 'asistencia/escanear_qr.html', {'qr_session': qr_session})

# asistencia/views.py (agregar esta vista)
@login_required
def exito_qr(request, registro_id):
    """Página de éxito después de escanear QR"""
    registro = get_object_or_404(RegistroAsistencia, id=registro_id, estudiante=request.user)
    return render(request, 'asistencia/exito_qr.html', {'registro': registro})

@login_required
@colaborador_required
def historial_asistencia(request):
    """Historial de asistencias registradas"""
    asistencias = RegistroAsistencia.objects.filter(
        registrado_por=request.user
    ).select_related('estudiante').order_by('-fecha', '-hora_registro')

    # Filtros
    fecha = request.GET.get('fecha')
    if fecha:
        asistencias = asistencias.filter(fecha=fecha)

    estado = request.GET.get('estado')
    if estado:
        asistencias = asistencias.filter(estado=estado)

    context = {
        'asistencias': asistencias,
        'filtro_fecha': fecha,
        'filtro_estado': estado,
    }
    return render(request, 'asistencia/historial.html', context)

@login_required
@colaborador_required
def exito_registro(request, registro_id):
    """Página de confirmación de registro exitoso"""
    registro = get_object_or_404(RegistroAsistencia, id=registro_id, registrado_por=request.user)
    return render(request, 'asistencia/exito_registro.html', {'registro': registro})

# Funciones auxiliares
# asistencia/views.py (actualizar esta función)
def obtener_actividades_estudiante(estudiante):
    """Obtener actividades en las que está inscrito el estudiante - Versión robusta"""
    actividades = []

    try:
        # Deportes
        from deportes.models import InscripcionDeporte
        inscripciones_deporte = InscripcionDeporte.objects.filter(
            estudiante=estudiante, estado='Activa'
        ).select_related('horario', 'horario__deporte')

        for insc in inscripciones_deporte:
            actividades.append({
                'tipo': 'deporte',
                'id': insc.horario.deporte.id,
                'nombre': f"{insc.horario.deporte.nombre} - {insc.horario.dia} {insc.horario.horario}",
                'detalles': f"Día: {insc.horario.dia}, Horario: {insc.horario.horario}, Lugar: {insc.horario.espacio}"
            })
    except Exception as e:
        print(f"Error obteniendo deportes: {e}")

    try:
        # PSU
        from psu.models import InscripcionActividad
        inscripciones_psu = InscripcionActividad.objects.filter(
            estudiante=estudiante
        ).select_related('actividad')

        for insc in inscripciones_psu:
            # Manejar fecha de forma segura
            fecha_info = "Fecha no definida"
            if hasattr(insc.actividad, 'fecha') and insc.actividad.fecha:
                fecha_info = insc.actividad.fecha.strftime('%d/%m/%Y')

            coordinador = getattr(insc.actividad, 'nombre_coordinador', 'No definido')

            actividades.append({
                'tipo': 'psu',
                'id': insc.actividad.id,
                'nombre': f"PSU: {insc.actividad.nombre_actividad}",
                'detalles': f"Fecha: {fecha_info}, Coordinador: {coordinador}"
            })
    except Exception as e:
        print(f"Error obteniendo PSU: {e}")

    try:
        # CAD
        from cad.models import InscripcionCAD
        inscripciones_cad = InscripcionCAD.objects.filter(
            estudiante=estudiante, estado='Activa'
        ).select_related('horario', 'horario__actividad')

        for insc in inscripciones_cad:
            tipo_display = "No definido"
            if hasattr(insc.horario.actividad, 'get_tipo_display'):
                tipo_display = insc.horario.actividad.get_tipo_display()

            actividades.append({
                'tipo': 'cad',
                'id': insc.horario.actividad.id,
                'nombre': f"CAD: {insc.horario.actividad.nombre}",
                'detalles': f"Día: {insc.horario.dia}, Horario: {insc.horario.horario}, Tipo: {tipo_display}"
            })
    except Exception as e:
        print(f"Error obteniendo CAD: {e}")

    return actividades

def obtener_nombre_actividad(tipo, id):
    """Obtener nombre de actividad por tipo e ID"""
    try:
        if tipo == 'deporte':
            from deportes.models import Deporte
            return Deporte.objects.get(id=id).nombre
        elif tipo == 'psu':
            from psu.models import ActividadPSU
            return ActividadPSU.objects.get(id=id).nombre_actividad
        elif tipo == 'cad':
            from cad.models import ActividadCAD
            return ActividadCAD.objects.get(id=id).nombre
    except:
        return "Actividad no encontrada"

# asistencia/views.py (versión mejorada de reportes_actividades)
@login_required
@colaborador_required
def reportes_actividades(request):
    """Vista principal de reportes por actividad - Versión mejorada"""
    # Obtener actividades únicas registradas por este colaborador
    actividades_registradas = RegistroAsistencia.objects.filter(
        registrado_por=request.user
    ).values('actividad_tipo', 'actividad_id', 'actividad_nombre').distinct()

    # Agrupar por actividad
    actividades_agrupadas = {}
    for actividad in actividades_registradas:
        key = f"{actividad['actividad_tipo']}_{actividad['actividad_id']}"
        if key not in actividades_agrupadas:
            actividades_agrupadas[key] = {
                'tipo': actividad['actividad_tipo'],
                'id': actividad['actividad_id'],
                'nombre': actividad['actividad_nombre'],
                'total_registros': 0,
                'presentes': 0,
                'ausentes': 0,
                'justificados': 0,
                'tardanzas': 0,
                'porcentaje_asistencia': 0,
                'ultima_fecha': None,
                'total_estudiantes_unicos': 0,
                'frecuencia_promedio': 0
            }

    # Calcular estadísticas para cada actividad
    for key, actividad_data in actividades_agrupadas.items():
        registros_actividad = RegistroAsistencia.objects.filter(
            registrado_por=request.user,
            actividad_tipo=actividad_data['tipo'],
            actividad_id=actividad_data['id']
        )

        actividad_data['total_registros'] = registros_actividad.count()
        actividad_data['presentes'] = registros_actividad.filter(estado='presente').count()
        actividad_data['ausentes'] = registros_actividad.filter(estado='ausente').count()
        actividad_data['justificados'] = registros_actividad.filter(estado='justificado').count()
        actividad_data['tardanzas'] = registros_actividad.filter(estado='tardanza').count()

        # Calcular porcentaje de asistencia (presentes / total)
        if actividad_data['total_registros'] > 0:
            actividad_data['porcentaje_asistencia'] = round(
                (actividad_data['presentes'] / actividad_data['total_registros']) * 100, 1
            )

        # Obtener última fecha de registro
        ultimo_registro = registros_actividad.order_by('-fecha').first()
        if ultimo_registro:
            actividad_data['ultima_fecha'] = ultimo_registro.fecha

        # Calcular estudiantes únicos
        actividad_data['total_estudiantes_unicos'] = registros_actividad.values('estudiante').distinct().count()

        # Calcular frecuencia promedio (registros por estudiante)
        if actividad_data['total_estudiantes_unicos'] > 0:
            actividad_data['frecuencia_promedio'] = round(
                actividad_data['total_registros'] / actividad_data['total_estudiantes_unicos'], 1
            )

    # Convertir a lista para el template
    actividades_con_estadisticas = list(actividades_agrupadas.values())

    # Ordenar por total de registros (más activos primero)
    actividades_con_estadisticas.sort(key=lambda x: x['total_registros'], reverse=True)

    # Estadísticas generales
    total_registros_general = sum(a['total_registros'] for a in actividades_con_estadisticas)
    total_presentes_general = sum(a['presentes'] for a in actividades_con_estadisticas)
    porcentaje_asistencia_general = round(
        (total_presentes_general / total_registros_general * 100), 1
    ) if total_registros_general > 0 else 0

    context = {
        'actividades': actividades_con_estadisticas,
        'total_actividades': len(actividades_con_estadisticas),
        'total_registros_general': total_registros_general,
        'total_presentes_general': total_presentes_general,
        'porcentaje_asistencia_general': porcentaje_asistencia_general,
    }

    return render(request, 'asistencia/reportes_actividades.html', context)

@login_required
@colaborador_required
def detalle_actividad(request, actividad_tipo, actividad_id):
    """Vista detallada de una actividad específica"""
    # Obtener todos los registros de esta actividad
    registros = RegistroAsistencia.objects.filter(
        registrado_por=request.user,
        actividad_tipo=actividad_tipo,
        actividad_id=actividad_id
    ).select_related('estudiante').order_by('-fecha', '-hora_registro')

    if not registros.exists():
        return redirect('asistencia:reportes_actividades')

    # Estadísticas generales
    total_registros = registros.count()
    presentes = registros.filter(estado='presente').count()
    ausentes = registros.filter(estado='ausente').count()
    justificados = registros.filter(estado='justificado').count()
    tardanzas = registros.filter(estado='tardanza').count()

    porcentaje_asistencia = round((presentes / total_registros) * 100, 1) if total_registros > 0 else 0

    # Estadísticas por fecha
    registros_por_fecha = registros.values('fecha').annotate(
        total=Count('id'),
        presentes=Count('id', filter=Q(estado='presente')),
        ausentes=Count('id', filter=Q(estado='ausente')),
        justificados=Count('id', filter=Q(estado='justificado')),
        tardanzas=Count('id', filter=Q(estado='tardanza'))
    ).order_by('-fecha')

    # Top estudiantes (más registros)
    top_estudiantes = registros.values(
        'estudiante__username',
        'estudiante__first_name',
        'estudiante__last_name'
    ).annotate(
        total=Count('id'),
        presentes=Count('id', filter=Q(estado='presente')),
        ausentes=Count('id', filter=Q(estado='ausente'))
    ).order_by('-total')[:10]

    actividad_nombre = registros.first().actividad_nombre

    context = {
        'actividad_tipo': actividad_tipo,
        'actividad_id': actividad_id,
        'actividad_nombre': actividad_nombre,
        'registros': registros,
        'total_registros': total_registros,
        'presentes': presentes,
        'ausentes': ausentes,
        'justificados': justificados,
        'tardanzas': tardanzas,
        'porcentaje_asistencia': porcentaje_asistencia,
        'registros_por_fecha': registros_por_fecha,
        'top_estudiantes': top_estudiantes,
    }

    return render(request, 'asistencia/detalle_actividad.html', context)

@login_required
@colaborador_required
def exportar_reporte_actividad(request, actividad_tipo, actividad_id):
    """Exportar reporte de actividad a CSV"""
    import csv
    from django.http import HttpResponse

    registros = RegistroAsistencia.objects.filter(
        registrado_por=request.user,
        actividad_tipo=actividad_tipo,
        actividad_id=actividad_id
    ).select_related('estudiante').order_by('fecha', 'hora_registro')

    if not registros.exists():
        return redirect('asistencia:reportes_actividades')

    actividad_nombre = registros.first().actividad_nombre

    # Crear respuesta HTTP con archivo CSV
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="reporte_{actividad_nombre}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Reporte de Asistencia', actividad_nombre])
    writer.writerow(['Tipo', actividad_tipo, 'ID', actividad_id])
    writer.writerow([])
    writer.writerow(['Fecha', 'Estudiante', 'Username', 'Estado', 'Hora', 'Observaciones'])

    for registro in registros:
        writer.writerow([
            registro.fecha.strftime('%d/%m/%Y'),
            registro.estudiante.get_full_name() or registro.estudiante.username,
            registro.estudiante.username,
            registro.get_estado_display(),
            registro.hora_registro.strftime('%H:%M'),
            registro.observaciones or ''
        ])

    return response