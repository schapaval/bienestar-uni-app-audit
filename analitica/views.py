# analitica/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from users.decorators import colaborador_required
from deportes.models import InscripcionDeporte, HorarioDeporte
from psu.models import InscripcionActividad, ActividadPSU
from cad.models import InscripcionCAD, HorarioActividadCAD

# analitica/views.py (modificar la vista principal)
@login_required
@colaborador_required
def dashboard_popularidad(request):
    """Dashboard principal de popularidad de actividades"""

    # Obtener top 5 actividades por categoría
    top_deportes = obtener_top_deportes()
    top_psu = obtener_top_psu()
    top_cad = obtener_top_cad()

    # También obtener bottom 3 para mostrar comparación rápida
    bottom_deportes = obtener_bottom_deportes(limite=3)
    bottom_psu = obtener_bottom_psu(limite=3)
    bottom_cad = obtener_bottom_cad(limite=3)

    # Estadísticas generales
    stats_generales = {
        'total_deportes': len(top_deportes),
        'total_psu': len(top_psu),
        'total_cad': len(top_cad),
        'max_inscritos': max(
            [item['total_inscritos'] for item in top_deportes + top_psu + top_cad] or [0]
        ),
        'tiene_datos_bottom': any([bottom_deportes, bottom_psu, bottom_cad])
    }

    context = {
        'top_deportes': top_deportes,
        'top_psu': top_psu,
        'top_cad': top_cad,
        'bottom_deportes': bottom_deportes,
        'bottom_psu': bottom_psu,
        'bottom_cad': bottom_cad,
        'stats_generales': stats_generales,
        'vista_completa': False,
    }

    return render(request, 'analitica/dashboard_popularidad.html', context)

def obtener_top_deportes(limite=5):
    """Obtener los 5 deportes con más inscritos"""
    try:
        # Agrupar por deporte y contar inscripciones activas
        deportes_populares = InscripcionDeporte.objects.filter(
            estado='Activa'
        ).values(
            'horario__deporte__id',
            'horario__deporte__nombre',
            'horario__deporte__imagen_url'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('-total_inscritos')[:limite]

        resultado = []
        for deporte in deportes_populares:
            # Obtener todos los horarios para este deporte
            horarios = HorarioDeporte.objects.filter(
                deporte_id=deporte['horario__deporte__id']
            ).values('dia', 'horario', 'espacio', 'profesor')

            resultado.append({
                'id': deporte['horario__deporte__id'],
                'nombre': deporte['horario__deporte__nombre'],
                'imagen_url': deporte['horario__deporte__imagen_url'],
                'total_inscritos': deporte['total_inscritos'],
                'horarios': list(horarios),
                'tipo': 'deporte'
            })

        return resultado
    except Exception as e:
        print(f"Error obteniendo deportes populares: {e}")
        return []

def obtener_top_psu(limite=5):
    """Obtener las 5 actividades PSU con más inscritos"""
    try:
        actividades_populares = InscripcionActividad.objects.values(
            'actividad__id',
            'actividad__nombre_actividad',
            'actividad__fecha',
            'actividad__imagen_url',
            'actividad__cupo_maximo'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('-total_inscritos')[:limite]

        resultado = []
        for actividad in actividades_populares:
            resultado.append({
                'id': actividad['actividad__id'],
                'nombre': actividad['actividad__nombre_actividad'],
                'imagen_url': actividad['actividad__imagen_url'],
                'fecha': actividad['actividad__fecha'],
                'cupo_maximo': actividad['actividad__cupo_maximo'],
                'total_inscritos': actividad['total_inscritos'],
                'porcentaje_ocupacion': calcular_porcentaje_ocupacion(
                    actividad['total_inscritos'],
                    actividad['actividad__cupo_maximo']
                ),
                'tipo': 'psu'
            })

        return resultado
    except Exception as e:
        print(f"Error obteniendo PSU populares: {e}")
        return []

def obtener_top_cad(limite=5):
    """Obtener las 5 actividades CAD con más inscritos"""
    try:
        actividades_populares = InscripcionCAD.objects.filter(
            estado='Activa'
        ).values(
            'horario__actividad__id',
            'horario__actividad__nombre',
            'horario__actividad__tipo',
            'horario__actividad__imagen_url'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('-total_inscritos')[:limite]

        resultado = []
        for actividad in actividades_populares:
            # Obtener horarios para esta actividad
            horarios = HorarioActividadCAD.objects.filter(
                actividad_id=actividad['horario__actividad__id']
            ).values('dia', 'horario', 'espacio', 'profesor')

            resultado.append({
                'id': actividad['horario__actividad__id'],
                'nombre': actividad['horario__actividad__nombre'],
                'tipo_actividad': actividad['horario__actividad__tipo'],
                'imagen_url': actividad['horario__actividad__imagen_url'],
                'total_inscritos': actividad['total_inscritos'],
                'horarios': list(horarios),
                'tipo': 'cad'
            })

        return resultado
    except Exception as e:
        print(f"Error obteniendo CAD populares: {e}")
        return []

def calcular_porcentaje_ocupacion(inscritos, cupo_maximo):
    """Calcular porcentaje de ocupación"""
    if cupo_maximo == 0:
        return 0
    return round((inscritos / cupo_maximo) * 100, 1)

@login_required
@colaborador_required
def reporte_detallado_popularidad(request, tipo_actividad):
    """Vista detallada para un tipo específico de actividad"""

    if tipo_actividad == 'deporte':
        actividades = obtener_top_deportes(limite=20)
        titulo = "Deportes Más Populares"
    elif tipo_actividad == 'psu':
        actividades = obtener_top_psu(limite=20)
        titulo = "Actividades PSU Más Populares"
    elif tipo_actividad == 'cad':
        actividades = obtener_top_cad(limite=20)
        titulo = "Actividades CAD Más Populares"
    else:
        actividades = []
        titulo = "Actividades Populares"

    # Calcular estadísticas para el template
    stats = calcular_estadisticas_detalladas(actividades)

    context = {
        'actividades': actividades,
        'titulo': titulo,
        'tipo_actividad': tipo_actividad,
        'stats': stats,
    }

    return render(request, 'analitica/reporte_detallado.html', context)

# analitica/views.py (agregar estas nuevas funciones)
@login_required
@colaborador_required
def dashboard_popularidad_completo(request):
    """Dashboard completo con actividades más y menos populares"""

    # Obtener top 5 actividades más populares por categoría
    top_deportes = obtener_top_deportes(limite=5)
    top_psu = obtener_top_psu(limite=5)
    top_cad = obtener_top_cad(limite=5)

    # Obtener bottom 5 actividades menos populares por categoría
    bottom_deportes = obtener_bottom_deportes(limite=5)
    bottom_psu = obtener_bottom_psu(limite=5)
    bottom_cad = obtener_bottom_cad(limite=5)

    # Estadísticas generales
    stats_generales = calcular_estadisticas_completas(
        top_deportes + top_psu + top_cad,
        bottom_deportes + bottom_psu + bottom_cad
    )

    context = {
        'top_deportes': top_deportes,
        'top_psu': top_psu,
        'top_cad': top_cad,
        'bottom_deportes': bottom_deportes,
        'bottom_psu': bottom_psu,
        'bottom_cad': bottom_cad,
        'stats_generales': stats_generales,
        'vista_completa': True,
    }

    return render(request, 'analitica/dashboard_popularidad_completo.html', context)

def obtener_bottom_deportes(limite=5):
    """Obtener los 5 deportes con MENOS inscritos"""
    try:
        deportes_menos_populares = InscripcionDeporte.objects.filter(
            estado='Activa'
        ).values(
            'horario__deporte__id',
            'horario__deporte__nombre',
            'horario__deporte__imagen_url'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('total_inscritos')[:limite]

        resultado = []
        for deporte in deportes_menos_populares:
            # Solo incluir deportes con al menos 1 horario
            horarios = HorarioDeporte.objects.filter(
                deporte_id=deporte['horario__deporte__id']
            )

            if horarios.exists():
                horarios_data = horarios.values('dia', 'horario', 'espacio', 'profesor')
                resultado.append({
                    'id': deporte['horario__deporte__id'],
                    'nombre': deporte['horario__deporte__nombre'],
                    'imagen_url': deporte['horario__deporte__imagen_url'],
                    'total_inscritos': deporte['total_inscritos'],
                    'horarios': list(horarios_data),
                    'tipo': 'deporte'
                })

        return resultado
    except Exception as e:
        print(f"Error obteniendo deportes menos populares: {e}")
        return []

def obtener_bottom_psu(limite=5):
    """Obtener las 5 actividades PSU con MENOS inscritos"""
    try:
        actividades_menos_populares = InscripcionActividad.objects.values(
            'actividad__id',
            'actividad__nombre_actividad',
            'actividad__fecha',
            'actividad__imagen_url',
            'actividad__cupo_maximo'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('total_inscritos')[:limite]

        resultado = []
        for actividad in actividades_menos_populares:
            resultado.append({
                'id': actividad['actividad__id'],
                'nombre': actividad['actividad__nombre_actividad'],
                'imagen_url': actividad['actividad__imagen_url'],
                'fecha': actividad['actividad__fecha'],
                'cupo_maximo': actividad['actividad__cupo_maximo'],
                'total_inscritos': actividad['total_inscritos'],
                'porcentaje_ocupacion': calcular_porcentaje_ocupacion(
                    actividad['total_inscritos'],
                    actividad['actividad__cupo_maximo']
                ),
                'tipo': 'psu'
            })

        return resultado
    except Exception as e:
        print(f"Error obteniendo PSU menos populares: {e}")
        return []

def obtener_bottom_cad(limite=5):
    """Obtener las 5 actividades CAD con MENOS inscritos"""
    try:
        actividades_menos_populares = InscripcionCAD.objects.filter(
            estado='Activa'
        ).values(
            'horario__actividad__id',
            'horario__actividad__nombre',
            'horario__actividad__tipo',
            'horario__actividad__imagen_url'
        ).annotate(
            total_inscritos=Count('id')
        ).order_by('total_inscritos')[:limite]

        resultado = []
        for actividad in actividades_menos_populares:
            # Solo incluir actividades con al menos 1 horario
            horarios = HorarioActividadCAD.objects.filter(
                actividad_id=actividad['horario__actividad__id']
            )

            if horarios.exists():
                horarios_data = horarios.values('dia', 'horario', 'espacio', 'profesor')
                resultado.append({
                    'id': actividad['horario__actividad__id'],
                    'nombre': actividad['horario__actividad__nombre'],
                    'tipo_actividad': actividad['horario__actividad__tipo'],
                    'imagen_url': actividad['horario__actividad__imagen_url'],
                    'total_inscritos': actividad['total_inscritos'],
                    'horarios': list(horarios_data),
                    'tipo': 'cad'
                })

        return resultado
    except Exception as e:
        print(f"Error obteniendo CAD menos populares: {e}")
        return []

def calcular_estadisticas_completas(top_actividades, bottom_actividades):
    """Calcular estadísticas completas incluyendo actividades populares y menos populares"""
    todas_actividades = top_actividades + bottom_actividades

    if not todas_actividades:
        return {
            'total_actividades': 0,
            'max_inscritos': 0,
            'min_inscritos': 0,
            'promedio_inscritos': 0,
            'total_inscritos_top': 0,
            'total_inscritos_bottom': 0,
        }

    total_inscritos = sum(item['total_inscritos'] for item in todas_actividades)
    max_inscritos = max(item['total_inscritos'] for item in todas_actividades)
    min_inscritos = min(item['total_inscritos'] for item in todas_actividades)

    return {
        'total_actividades': len(todas_actividades),
        'max_inscritos': max_inscritos,
        'min_inscritos': min_inscritos,
        'promedio_inscritos': round(total_inscritos / len(todas_actividades), 1),
        'total_inscritos_top': sum(item['total_inscritos'] for item in top_actividades),
        'total_inscritos_bottom': sum(item['total_inscritos'] for item in bottom_actividades),
    }

@login_required
@colaborador_required
def reporte_detallado_comparativo(request, tipo_actividad):
    """Vista detallada comparativa para un tipo específico de actividad"""

    if tipo_actividad == 'deporte':
        top_actividades = obtener_top_deportes(limite=10)
        bottom_actividades = obtener_bottom_deportes(limite=10)
        titulo = "Análisis Comparativo - Deportes"
    elif tipo_actividad == 'psu':
        top_actividades = obtener_top_psu(limite=10)
        bottom_actividades = obtener_bottom_psu(limite=10)
        titulo = "Análisis Comparativo - PSU"
    elif tipo_actividad == 'cad':
        top_actividades = obtener_top_cad(limite=10)
        bottom_actividades = obtener_bottom_cad(limite=10)
        titulo = "Análisis Comparativo - CAD"
    else:
        top_actividades = []
        bottom_actividades = []
        titulo = "Análisis Comparativo"

    # Calcular estadísticas para el template
    stats_top = calcular_estadisticas_detalladas(top_actividades)
    stats_bottom = calcular_estadisticas_detalladas(bottom_actividades)

    context = {
        'top_actividades': top_actividades,
        'bottom_actividades': bottom_actividades,
        'titulo': titulo,
        'tipo_actividad': tipo_actividad,
        'stats_top': stats_top,
        'stats_bottom': stats_bottom,
    }

    return render(request, 'analitica/reporte_comparativo.html', context)

def calcular_estadisticas_detalladas(actividades):
    """Calcular estadísticas detalladas para un conjunto de actividades"""
    if not actividades:
        return {
            'total': 0,
            'max_inscritos': 0,
            'min_inscritos': 0,
            'total_inscritos': 0,
            'promedio_inscritos': 0,
        }

    total_inscritos = sum(actividad['total_inscritos'] for actividad in actividades)

    return {
        'total': len(actividades),
        'max_inscritos': max(actividad['total_inscritos'] for actividad in actividades),
        'min_inscritos': min(actividad['total_inscritos'] for actividad in actividades),
        'total_inscritos': total_inscritos,
        'promedio_inscritos': round(total_inscritos / len(actividades), 1),
    }
