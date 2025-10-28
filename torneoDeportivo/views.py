from django.shortcuts import render, get_object_or_404
from .models import Torneo, Partido, Equipo, Participante, EventoPartido
from datetime import datetime
from django.db.models import Q
from collections import defaultdict
import operator
import json
from django.http import JsonResponse, Http404
from django.utils.text import slugify

# --- SERVICIO DE CÁLCULO DE ESTADÍSTICAS ---
# (Clase EstadisticasService se mantiene igual)
class EstadisticasService:
    # ... (Clase EstadisticasService completa aquí)
    """Calcula las estadísticas de participantes (Goles, Asistencias, Tarjetas)."""

    def __init__(self, partidos_queryset):
        # Filtramos eventos solo para partidos que están en el queryset
        partido_ids = partidos_queryset.values_list('id', flat=True)
        self.eventos = EventoPartido.objects.filter(
            partido_id__in=partido_ids
        ).select_related('participante', 'participante__equipo', 'asistencia')

        self.stats = defaultdict(lambda: {
            'id': None,
            'nombre': '',
            'foto_url': '',
            'equipo_nombre': '',
            'Goles': 0,
            'Asistencias': 0,
            'Amarillas': 0,
            'Rojas': 0,
        })

    def _procesar_eventos(self):
        """Procesa todos los eventos para construir las estadísticas."""
        for evento in self.eventos:
            p = evento.participante

            # Inicializar o actualizar datos básicos del participante
            if not self.stats[p.id]['id']:
                self.stats[p.id]['id'] = p.id
                self.stats[p.id]['nombre'] = p.nombre
                self.stats[p.id]['foto_url'] = p.foto_url
                self.stats[p.id]['equipo_nombre'] = p.equipo.nombre

            # Contar el evento
            if evento.tipo == 'Gol':
                self.stats[p.id]['Goles'] += 1

                # Contar asistencia si existe
                if evento.asistencia:
                    a = evento.asistencia
                    # Asegurarse de inicializar el asistente si no estaba en la lista de goleadores, etc.
                    if not self.stats[a.id]['id']:
                        self.stats[a.id]['id'] = a.id
                        self.stats[a.id]['nombre'] = a.nombre
                        self.stats[a.id]['foto_url'] = a.foto_url
                        self.stats[a.id]['equipo_nombre'] = a.equipo.nombre

                    self.stats[a.id]['Asistencias'] += 1

            elif evento.tipo == 'Asistencia':
                # Las asistencias se cuentan en el bloque 'Gol' para asegurar la relación directa.
                # Este 'elif' solo existe por si se registran asistencias sin gol asociado, pero
                # la lógica de la BD sugiere que deben ir ligadas al Gol. La lógica de Gol ya cubre esto.
                pass

            elif evento.tipo == 'Amarilla':
                self.stats[p.id]['Amarillas'] += 1
            elif evento.tipo == 'Roja':
                self.stats[p.id]['Rojas'] += 1

    def _obtener_top_stats(self, key, limit=3):
        """Filtra y ordena las estadísticas por la clave dada (ej: 'Goles')."""

        # 1. Convertir el diccionario a una lista de diccionarios de stats
        stats_list = list(self.stats.values())

        # 2. Filtrar solo los que tienen el valor > 0 para la categoría
        stats_list = [s for s in stats_list if s[key] > 0]

        # 3. Ordenar por el valor de la clave (de mayor a menor)
        stats_list.sort(key=operator.itemgetter(key), reverse=True)

        # 4. Devolver el top N y el resto para la opción 'Ver todos'
        top_n = stats_list[:limit]

        return top_n, stats_list

    def obtener_estadisticas_agrupadas(self):
        """Ejecuta el proceso y devuelve las estadísticas agrupadas."""
        self._procesar_eventos()

        goleadores_top, goleadores_all = self._obtener_top_stats('Goles')
        asistencias_top, asistencias_all = self._obtener_top_stats('Asistencias')
        amarillas_top, amarillas_all = self._obtener_top_stats('Amarillas')
        rojas_top, rojas_all = self._obtener_top_stats('Rojas')

        return {
            'goleadores': {'top': goleadores_top, 'all': goleadores_all},
            'asistencias': {'top': asistencias_top, 'all': asistencias_all},
            'amarillas': {'top': amarillas_top, 'all': amarillas_all},
            'rojas': {'top': rojas_top, 'all': rojas_all},
        }

# --- VISTAS EXISTENTES (con TablaDePosicionesService) y UTILIDADES (Mantener) ---

class TablaDePosicionesService:
    # (Clase TablaDePosicionesService completa aquí)
    """Calcula la tabla de posiciones basada en un queryset de partidos."""

    def __init__(self, partidos_queryset):
        self.partidos = partidos_queryset
        self.stats = {} # Diccionario para almacenar las estadísticas por Equipo ID

    def _inicializar_equipo(self, equipo):
        """Inicializa las estadísticas de un equipo si no existen."""
        if equipo.id not in self.stats:
            self.stats[equipo.id] = {
                'id': equipo.id,
                'nombre': equipo.nombre,
                'logo_url': equipo.logo_url,
                'PJ': 0, # Partidos Jugados
                'PG': 0, # Partidos Ganados
                'PE': 0, # Partidos Empatados
                'PP': 0, # Partidos Perdidos
                'GF': 0, # Goles a Favor
                'GC': 0, # Goles en Contra
                'DG': 0, # Diferencia de Gol
                'Pts': 0, # Puntos
            }

    def _procesar_partido(self, partido):
        """Procesa un solo partido si está finalizado."""

        home = partido.equipo_local
        away = partido.equipo_visitante
        score_h = partido.marcador_local
        score_a = partido.marcador_visitante

        self._inicializar_equipo(home)
        self._inicializar_equipo(away)

        # Solo procesamos si el partido está FINALIZADO y tiene marcador
        if partido.estado != 'Finalizado' or score_h is None or score_a is None:
            return

        # 1. Partidos Jugados (PJ)
        self.stats[home.id]['PJ'] += 1
        self.stats[away.id]['PJ'] += 1

        # 2. Goles (GF y GC)
        self.stats[home.id]['GF'] += score_h
        self.stats[home.id]['GC'] += score_a
        self.stats[away.id]['GF'] += score_a
        self.stats[away.id]['GC'] += score_h

        # 3. Puntos y Resultados (PG, PE, PP)
        if score_h > score_a:
            # Gana Local
            self.stats[home.id]['PG'] += 1
            self.stats[home.id]['Pts'] += 3
            self.stats[away.id]['PP'] += 1
        elif score_h < score_a:
            # Gana Visitante
            self.stats[away.id]['PG'] += 1
            self.stats[away.id]['Pts'] += 3
            self.stats[home.id]['PP'] += 1
        else:
            # Empate
            self.stats[home.id]['PE'] += 1
            self.stats[home.id]['Pts'] += 1
            self.stats[away.id]['PE'] += 1
            self.stats[away.id]['Pts'] += 1

    def _calcular_diferencia_gol(self):
        """Calcula la Diferencia de Gol (DG) para todos los equipos."""
        for equipo_stats in self.stats.values():
            equipo_stats['DG'] = equipo_stats['GF'] - equipo_stats['GC']

    def _ordenar_tabla(self):
        """Ordena la tabla por Pts, luego DG, luego GF (criterios de desempate en fútbol)."""

        # 1. Convertir el diccionario de estadísticas a una lista de valores
        tabla = list(self.stats.values())

        # 2. Aplicar el orden (mayor a menor): Pts, luego DG, luego GF
        # Los criterios se aplican en orden inverso en sorted()
        tabla.sort(key=operator.itemgetter('Pts', 'DG', 'GF'), reverse=True)

        # 3. Asignar Posición
        for i, equipo in enumerate(tabla):
            equipo['Pos'] = i + 1

        return tabla

    def obtener_tabla(self):
        """Ejecuta todo el proceso de cálculo."""
        for partido in self.partidos:
            self._procesar_partido(partido)

        self._calcular_diferencia_gol()

        return self._ordenar_tabla()


# --- FUNCIONES DE UTILIDAD (Mantener) ---

def format_time(time_obj):
    """Formatea el objeto time a un string legible (ej: 02:00 p.m.)."""
    if time_obj:
        formatted_time = time_obj.strftime('%I:%M %p')
        return formatted_time.lstrip('0').replace(' AM', ' a.m.').replace(' PM', ' p.m.')
    return None

def get_fase_and_partidos(request, torneo_actual, default_fase='Fase de Grupos'):
    """Función auxiliar para obtener la fase y el queryset de partidos."""
    all_fases = [choice[0] for choice in Partido.FASE_CHOICES]
    selected_fase = request.GET.get('fase', default_fase)

    if selected_fase not in all_fases:
        selected_fase = default_fase

    # Solo obtenemos partidos finalizados si es para estadísticas o tabla
    partidos_queryset = Partido.objects.filter(
        torneo=torneo_actual,
        fase=selected_fase
    ).select_related(
        'equipo_local', 'equipo_visitante'
    ).order_by('fecha', 'grupo', 'hora')

    return selected_fase, all_fases, partidos_queryset

# --- NUEVA VISTA: INDEX/HUB DE TORNEOS ---

def torneo_index(request):
    """Muestra una lista de todos los torneos disponibles para los estudiantes."""

    # Obtener todos los torneos
    torneos_disponibles = Torneo.objects.all().order_by('fecha_inicio_inscripcion')

    # Actualizar estados automáticos antes de mostrar
    for torneo in torneos_disponibles:
        torneo.actualizar_estado_automatico()
        torneo.save()

    context = {
        'torneos': torneos_disponibles,
        'view_name': 'torneo_index'
    }
    return render(request, 'torneoDeportivo/torneos_hub.html', context)


# --- VISTA DE PARTIDOS (Mantener) ---

def torneo_partidos(request, torneo_slug):
    """Muestra la vista de partidos, filtrando por el torneo y la fase seleccionada."""
    try:
        torneo_actual = get_object_or_404(Torneo, slug=torneo_slug)

        selected_fase, all_fases, partidos = get_fase_and_partidos(request, torneo_actual)

        # 4. Procesar y agrupar los datos (La lógica de agrupación permanece)
        partidos_por_dia = {}

        for p in partidos:
            fecha_str = p.fecha.strftime('%Y-%m-%d')

            if fecha_str not in partidos_por_dia:
                partidos_por_dia[fecha_str] = {
                    'day': p.fecha.strftime('%A'),
                    'date': p.fecha.strftime('%d de %B').replace(' 0', ' ').capitalize(),
                    'groups': {}
                }

            grupo_nombre = p.grupo if p.grupo else 'Partidos sin Grupo'

            if grupo_nombre not in partidos_por_dia[fecha_str]['groups']:
                partidos_por_dia[fecha_str]['groups'][grupo_nombre] = []

            # Formatear el partido
            partido_formato = {
                'home': {
                    'name': p.equipo_local.nombre,
                    'img_url': p.equipo_local.logo_url
                },
                'away': {
                    'name': p.equipo_visitante.nombre,
                    'img_url': p.equipo_visitante.logo_url
                },
                'score': {
                    'home': p.marcador_local,
                    'away': p.marcador_visitante
                } if p.estado == 'Finalizado' else None,

                'status': p.get_estado_display(),
                'time': format_time(p.hora) if p.estado == 'Programado' else None
            }

            partidos_por_dia[fecha_str]['groups'][grupo_nombre].append(partido_formato)

        # 5. Convertir la estructura intermedia a la lista final para la plantilla
        tournament_data = []
        for dia_data in partidos_por_dia.values():
            grupos_list = [{'name': k, 'matches': v} for k, v in dia_data['groups'].items()]
            dia_data['groups'] = grupos_list
            tournament_data.append(dia_data)

        # Contexto
        context = {
            'view_name': 'partidos', # Identificador de la vista
            'tournament_data': tournament_data,
            'torneo_nombre': torneo_actual.nombre,
            'torneo_slug': torneo_slug,
            'current_fase': selected_fase,
            'all_fases': all_fases,
        }
        return render(request, 'torneoDeportivo/torneo_view.html', context)

    except Torneo.DoesNotExist:
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': f"Torneo '{torneo_slug}' no encontrado."})
    except Exception as e:
        print(f"ERROR: Fallo general en vista de partidos: {e}")
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': "Error interno del servidor al cargar los partidos."})

# --- VISTA DE TABLA (Mantener) ---

def torneo_tabla(request, torneo_slug):
    """Muestra la tabla de posiciones calculada para una fase específica."""
    try:
        torneo_actual = get_object_or_404(Torneo, slug=torneo_slug)

        # Reutilizamos la función auxiliar
        selected_fase, all_fases, partidos_queryset = get_fase_and_partidos(request, torneo_actual)

        # 1. Ejecutar el servicio de cálculo
        service = TablaDePosicionesService(partidos_queryset)
        tabla_posiciones = service.obtener_tabla()

        # Si no hay equipos con estadísticas (posiblemente la fase no tiene partidos)
        if not tabla_posiciones and partidos_queryset.count() == 0:
            mensaje_vacio = f"No hay partidos registrados en la fase '{selected_fase}' para calcular la tabla."
        else:
            mensaje_vacio = None

        context = {
            'view_name': 'tabla', # Identificador de la vista
            'tabla_posiciones': tabla_posiciones,
            'mensaje_vacio': mensaje_vacio,
            'torneo_nombre': torneo_actual.nombre,
            'torneo_slug': torneo_slug,
            'current_fase': selected_fase,
            'all_fases': all_fases,
        }
        return render(request, 'torneoDeportivo/torneo_view.html', context)

    except Torneo.DoesNotExist:
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': f"Torneo '{torneo_slug}' no encontrado."})
    except Exception as e:
        print(f"ERROR: Fallo general en vista de tabla: {e}")
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': "Error interno del servidor al cargar la tabla."})

# --- VISTA DE ESTADÍSTICAS (Mantener) ---

def torneo_estadisticas(request, torneo_slug):
    """Muestra las estadísticas de participantes (Goleadores, Asistencias, Tarjetas) para una fase específica."""
    try:
        torneo_actual = get_object_or_404(Torneo, slug=torneo_slug)

        # Obtenemos solo partidos finalizados para el cálculo de estadísticas
        selected_fase, all_fases, partidos_queryset = get_fase_and_partidos(request, torneo_actual)

        # 1. Ejecutar el servicio de estadísticas
        service = EstadisticasService(partidos_queryset)
        stats_agrupadas = service.obtener_estadisticas_agrupadas()

        # 2. Verificar si hay estadísticas
        tiene_stats = any(s['all'] for s in stats_agrupadas.values())

        if not tiene_stats and partidos_queryset.count() == 0:
            mensaje_vacio = f"No hay partidos registrados en la fase '{selected_fase}' para calcular estadísticas."
        elif not tiene_stats:
            mensaje_vacio = "No hay eventos (goles, asistencias, tarjetas) registrados en los partidos finalizados de esta fase."
        else:
            mensaje_vacio = None

        context = {
            'view_name': 'estadisticas', # Identificador de la vista
            'stats_agrupadas': stats_agrupadas,
            'mensaje_vacio': mensaje_vacio,
            'torneo_nombre': torneo_actual.nombre,
            'torneo_slug': torneo_slug,
            'current_fase': selected_fase,
            'all_fases': all_fases,
        }
        return render(request, 'torneoDeportivo/torneo_view.html', context)

    except Torneo.DoesNotExist:
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': f"Torneo '{torneo_slug}' no encontrado."})
    except Exception as e:
        print(f"ERROR: Fallo general en vista de estadísticas: {e}")
        return render(request, 'torneoDeportivo/torneo_view.html', {'error': "Error interno del servidor al cargar las estadísticas."})

# --- VISTA DE GESTIÓN (Mantener) ---

def torneo_manager(request):
    """
    Panel de administración para la gestión de Torneos, Equipos, Participantes,
    Partidos y Eventos (sin usar el Admin de Django).
    """
    if request.method == 'POST':
        action = request.POST.get('action')

        try:
            if action == 'create_torneo':
                nombre = request.POST['nombre']
                etapa_actual = request.POST.get('etapa_actual', 'Fase de Grupos')

                # NUEVOS CAMPOS DE FECHAS
                fecha_inicio_inscripcion = request.POST.get('fecha_inicio_inscripcion')
                fecha_fin_inscripcion = request.POST.get('fecha_fin_inscripcion')
                fecha_inicio_torneo = request.POST.get('fecha_inicio_torneo')
                fecha_fin_torneo = request.POST.get('fecha_fin_torneo')

                # Convertir fechas de string a date
                from datetime import datetime

                fecha_inicio_inscripcion_obj = None
                if fecha_inicio_inscripcion:
                    fecha_inicio_inscripcion_obj = datetime.strptime(fecha_inicio_inscripcion, '%Y-%m-%d').date()

                fecha_fin_inscripcion_obj = None
                if fecha_fin_inscripcion:
                    fecha_fin_inscripcion_obj = datetime.strptime(fecha_fin_inscripcion, '%Y-%m-%d').date()

                fecha_inicio_torneo_obj = None
                if fecha_inicio_torneo:
                    fecha_inicio_torneo_obj = datetime.strptime(fecha_inicio_torneo, '%Y-%m-%d').date()

                fecha_fin_torneo_obj = None
                if fecha_fin_torneo:
                    fecha_fin_torneo_obj = datetime.strptime(fecha_fin_torneo, '%Y-%m-%d').date()

                # Crear el torneo con todos los campos
                torneo = Torneo.objects.create(
                    nombre=nombre,
                    etapa_actual=etapa_actual,
                    fecha_inicio_inscripcion=fecha_inicio_inscripcion_obj,
                    fecha_fin_inscripcion=fecha_fin_inscripcion_obj,
                    fecha_inicio_torneo=fecha_inicio_torneo_obj,
                    fecha_fin_torneo=fecha_fin_torneo_obj
                )

                return JsonResponse({
                    'status': 'success',
                    'message': f'Torneo "{nombre}" creado con éxito. Estado: {torneo.get_estado_display_automatico()}'
                })

            elif action == 'create_evento':
                # Validar y convertir datos
                partido_id = request.POST['partido']
                participante_id = request.POST['participante']
                tipo = request.POST['tipo']
                minuto_str = request.POST.get('minuto')
                asistencia_id = request.POST.get('asistencia')

                # Obtener objetos relacionados
                partido = get_object_or_404(Partido, id=partido_id)
                participante = get_object_or_404(Participante, id=participante_id)

                asistencia = None
                if asistencia_id:
                    asistencia = get_object_or_404(Participante, id=asistencia_id)

                minuto = int(minuto_str) if minuto_str else None

                # Crear el evento
                EventoPartido.objects.create(
                    partido=partido,
                    participante=participante,
                    tipo=tipo,
                    minuto=minuto,
                    asistencia=asistencia
                )
                return JsonResponse({'status': 'success', 'message': f'Evento "{tipo}" registrado con éxito. Actualiza para ver el cambio.'})

            else:
                return JsonResponse({'status': 'error', 'message': 'Acción no reconocida.'}, status=400)

        except Exception as e:
            print(f"ERROR en POST de Manager ({action}): {e}")
            return JsonResponse({'status': 'error', 'message': f'Error al guardar en la BD: {e}'}, status=500)

    # --- Lógica GET (Carga de datos para selectores y filtrado) ---
    else:
        torneos = Torneo.objects.all()
        equipos = Equipo.objects.all()

        # Cargamos participantes con su equipo relacionado (para selectores de Participante y Asistencia)
        participantes_por_equipo = {}
        for equipo in equipos:
            participantes_por_equipo[equipo.id] = list(
                Participante.objects.filter(equipo=equipo).values('id', 'nombre')
            )

        # --- Lógica NUEVA: Agrupar partidos por Torneo ID ---
        partidos_por_torneo = defaultdict(list)

        # Obtener todos los partidos con los nombres de equipos relacionados
        partidos_qs = Partido.objects.select_related(
            'torneo', 'equipo_local', 'equipo_visitante'
        ).all().order_by('fecha', 'hora')

        for p in partidos_qs:
            # Crear una representación legible para JavaScript
            partido_data = {
                'id': p.id,
                'local_nombre': p.equipo_local.nombre,
                'visitante_nombre': p.equipo_visitante.nombre,
                'fase': p.fase,
                'fecha_hora_display': f"{p.fecha.strftime('%d/%m')} - {p.get_estado_display()}"
            }
            # Agrupar por ID del torneo
            partidos_por_torneo[p.torneo.id].append(partido_data)

        # El resultado es un diccionario donde las claves son IDs de torneo (int)
        # y los valores son listas de partidos (dicts).

        context = {
            'torneos': torneos,
            'equipos': equipos,
            'FASE_CHOICES': Partido.FASE_CHOICES,
            'ESTADO_CHOICES': Partido.ESTADO_CHOICES,
            'TIPO_EVENTO_CHOICES': EventoPartido.TIPO_EVENTO_CHOICES,

            # Serializar datos para JavaScript:
            'participantes_por_equipo_json': json.dumps(participantes_por_equipo),
            'partidos_por_torneo_json': json.dumps(partidos_por_torneo), # <-- NUEVA DATA
        }

        return render(request, 'torneoDeportivo/torneo_manager.html', context)

def torneo_editar_partidos(request, torneo_slug):
    """
    Vista para edición rápida de resultados de partidos.
    Solo accesible para colaboradores.
    """
    if not request.user.is_authenticated or not request.user.es_colaborador():
        raise Http404("No tienes permisos para acceder a esta página.")

    try:
        torneo_actual = get_object_or_404(Torneo, slug=torneo_slug)

        # Obtener parámetros de filtrado
        selected_fase = request.GET.get('fase', 'Fase de Grupos')
        all_fases = [choice[0] for choice in Partido.FASE_CHOICES]

        if selected_fase not in all_fases:
            selected_fase = 'Fase de Grupos'

        # Obtener partidos con información relacionada
        partidos = Partido.objects.filter(
            torneo=torneo_actual,
            fase=selected_fase
        ).select_related(
            'equipo_local', 'equipo_visitante'
        ).order_by('fecha', 'grupo', 'hora')

        # Procesar POST para actualizar partidos
        if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            partido_id = request.POST.get('partido_id')
            marcador_local = request.POST.get('marcador_local')
            marcador_visitante = request.POST.get('marcador_visitante')
            estado = request.POST.get('estado')

            print(f"DEBUG: Recibiendo actualización - Partido: {partido_id}, Local: {marcador_local}, Visitante: {marcador_visitante}, Estado: {estado}")

            try:
                partido = Partido.objects.get(id=partido_id, torneo=torneo_actual)

                # Actualizar campos si se proporcionaron
                if marcador_local is not None:
                    partido.marcador_local = int(marcador_local) if marcador_local != '' else None
                if marcador_visitante is not None:
                    partido.marcador_visitante = int(marcador_visitante) if marcador_visitante != '' else None
                if estado:
                    partido.estado = estado

                print(f"DEBUG: Guardando partido - Local: {partido.marcador_local}, Visitante: {partido.marcador_visitante}, Estado: {partido.estado}")

                partido.save()

                print(f"DEBUG: Partido guardado exitosamente")

                return JsonResponse({
                    'status': 'success',
                    'message': 'Partido actualizado correctamente',
                    'partido': {
                        'id': partido.id,
                        'marcador_local': partido.marcador_local,
                        'marcador_visitante': partido.marcador_visitante,
                        'estado': partido.estado,
                        'estado_display': partido.get_estado_display()
                    }
                })

            except Partido.DoesNotExist:
                print(f"DEBUG: Partido no encontrado - ID: {partido_id}")
                return JsonResponse({'status': 'error', 'message': 'Partido no encontrado'}, status=404)
            except ValueError as e:
                print(f"DEBUG: Error de valor - {e}")
                return JsonResponse({'status': 'error', 'message': 'Valores inválidos'}, status=400)
            except Exception as e:
                print(f"DEBUG: Error general - {e}")
                return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

        # Preparar datos para el template
        partidos_data = []
        for partido in partidos:
            partidos_data.append({
                'id': partido.id,
                'equipo_local': {
                    'nombre': partido.equipo_local.nombre,
                    'logo_url': partido.equipo_local.logo_url
                },
                'equipo_visitante': {
                    'nombre': partido.equipo_visitante.nombre,
                    'logo_url': partido.equipo_visitante.logo_url
                },
                'fecha': partido.fecha.strftime('%d/%m/%Y'),
                'hora': format_time(partido.hora) if partido.hora else '',
                'grupo': partido.grupo,
                'marcador_local': partido.marcador_local,
                'marcador_visitante': partido.marcador_visitante,
                'estado': partido.estado,
                'estado_display': partido.get_estado_display()
            })

        context = {
            'view_name': 'editar_partidos',
            'torneo_nombre': torneo_actual.nombre,
            'torneo_slug': torneo_slug,
            'current_fase': selected_fase,
            'all_fases': all_fases,
            'partidos': partidos_data,
            'ESTADO_CHOICES': Partido.ESTADO_CHOICES,
        }
        return render(request, 'torneoDeportivo/editar_partidos.html', context)

    except Torneo.DoesNotExist:
        raise Http404("Torneo no encontrado")
    except Exception as e:
        print(f"ERROR en vista editar_partidos: {e}")
        return render(request, 'torneoDeportivo/editar_partidos.html', {'error': 'Error interno del servidor'})

class EstadisticasEquipoService:
    """Calcula estadísticas detalladas para un equipo específico."""

    def __init__(self, equipo, partidos_queryset):
        self.equipo = equipo
        self.partidos = partidos_queryset
        self.stats = {}

    def calcular_estadisticas(self):
        """Calcula todas las estadísticas del equipo."""
        partidos_del_equipo = self.partidos.filter(
            Q(equipo_local=self.equipo) | Q(equipo_visitante=self.equipo),
            estado='Finalizado'
        )

        total_partidos = partidos_del_equipo.count()
        partidos_ganados = 0
        partidos_empatados = 0
        partidos_perdidos = 0
        goles_a_favor = 0
        goles_en_contra = 0

        for partido in partidos_del_equipo:
            es_local = partido.equipo_local == self.equipo
            goles_local = partido.marcador_local or 0
            goles_visitante = partido.marcador_visitante or 0

            if es_local:
                goles_a_favor += goles_local
                goles_en_contra += goles_visitante
                if goles_local > goles_visitante:
                    partidos_ganados += 1
                elif goles_local < goles_visitante:
                    partidos_perdidos += 1
                else:
                    partidos_empatados += 1
            else:
                goles_a_favor += goles_visitante
                goles_en_contra += goles_local
                if goles_visitante > goles_local:
                    partidos_ganados += 1
                elif goles_visitante < goles_local:
                    partidos_perdidos += 1
                else:
                    partidos_empatados += 1

        # Cálculos adicionales
        diferencia_goles = goles_a_favor - goles_en_contra
        puntos = (partidos_ganados * 3) + partidos_empatados
        efectividad = (puntos / (total_partidos * 3)) * 100 if total_partidos > 0 else 0

        # Estadísticas de rachas
        racha_actual = self._calcular_racha_actual(partidos_del_equipo)
        mayor_racha = self._calcular_mayor_racha(partidos_del_equipo)

        self.stats = {
            'equipo': {
                'id': self.equipo.id,
                'nombre': self.equipo.nombre,
                'logo_url': self.equipo.logo_url
            },
            'resumen': {
                'total_partidos': total_partidos,
                'partidos_ganados': partidos_ganados,
                'partidos_empatados': partidos_empatados,
                'partidos_perdidos': partidos_perdidos,
                'goles_a_favor': goles_a_favor,
                'goles_en_contra': goles_en_contra,
                'diferencia_goles': diferencia_goles,
                'puntos': puntos,
                'efectividad': round(efectividad, 1)
            },
            'porcentajes': {
                'ganados': round((partidos_ganados / total_partidos) * 100, 1) if total_partidos > 0 else 0,
                'empatados': round((partidos_empatados / total_partidos) * 100, 1) if total_partidos > 0 else 0,
                'perdidos': round((partidos_perdidos / total_partidos) * 100, 1) if total_partidos > 0 else 0,
            },
            'promedios': {
                'goles_favor_por_partido': round(goles_a_favor / total_partidos, 1) if total_partidos > 0 else 0,
                'goles_contra_por_partido': round(goles_en_contra / total_partidos, 1) if total_partidos > 0 else 0,
                'puntos_por_partido': round(puntos / total_partidos, 1) if total_partidos > 0 else 0,
            },
            'rachas': {
                'actual': racha_actual,
                'mayor_victorias': mayor_racha
            },
            'partidos_recientes': self._obtener_partidos_recientes(partidos_del_equipo)
        }

        return self.stats

    def _calcular_racha_actual(self, partidos):
        """Calcula la racha actual de resultados (últimos 5 partidos)."""
        partidos_ordenados = partidos.order_by('-fecha', '-hora')[:5]
        racha = []

        for partido in partidos_ordenados:
            es_local = partido.equipo_local == self.equipo
            goles_local = partido.marcador_local or 0
            goles_visitante = partido.marcador_visitante or 0

            if es_local:
                if goles_local > goles_visitante:
                    racha.append('G')
                elif goles_local < goles_visitante:
                    racha.append('P')
                else:
                    racha.append('E')
            else:
                if goles_visitante > goles_local:
                    racha.append('G')
                elif goles_visitante < goles_local:
                    racha.append('P')
                else:
                    racha.append('E')

        return racha

    def _calcular_mayor_racha(self, partidos):
        """Calcula la mayor racha de victorias consecutivas."""
        partidos_ordenados = partidos.order_by('fecha', 'hora')
        racha_actual = 0
        mayor_racha = 0

        for partido in partidos_ordenados:
            es_local = partido.equipo_local == self.equipo
            goles_local = partido.marcador_local or 0
            goles_visitante = partido.marcador_visitante or 0

            if es_local:
                gano = goles_local > goles_visitante
            else:
                gano = goles_visitante > goles_local

            if gano:
                racha_actual += 1
                mayor_racha = max(mayor_racha, racha_actual)
            else:
                racha_actual = 0

        return mayor_racha

    def _obtener_partidos_recientes(self, partidos):
        """Obtiene los últimos 5 partidos para mostrar en el dashboard."""
        partidos_recientes = partidos.order_by('-fecha', '-hora')[:5]
        resultados = []

        for partido in partidos_recientes:
            es_local = partido.equipo_local == self.equipo
            oponente = partido.equipo_local if not es_local else partido.equipo_visitante
            goles_propios = partido.marcador_local if es_local else partido.marcador_visitante
            goles_oponente = partido.marcador_visitante if es_local else partido.marcador_local

            if goles_propios > goles_oponente:
                resultado = 'victoria'
            elif goles_propios < goles_oponente:
                resultado = 'derrota'
            else:
                resultado = 'empate'

            resultados.append({
                'fecha': partido.fecha.strftime('%d/%m'),
                'oponente': oponente.nombre,
                'marcador': f"{goles_propios}-{goles_oponente}",
                'resultado': resultado,
                'es_local': es_local
            })

        return resultados

# --- VISTA DE DASHBOARD DE EQUIPOS ---
def equipo_dashboard(request, equipo_id=None):
    """
    Dashboard de estadísticas detalladas para un equipo específico.
    """
    try:
        # Obtener todos los equipos para el selector
        equipos = Equipo.objects.all().order_by('nombre')

        equipo_seleccionado = None
        estadisticas = None
        torneo_actual = None

        # Si se proporciona un equipo_id, mostrar ese equipo
        if equipo_id:
            equipo_seleccionado = get_object_or_404(Equipo, id=equipo_id)

            # Obtener el torneo activo (puedes modificar esta lógica según tu necesidad)
            torneo_actual = Torneo.objects.first()  # O el torneo que quieras usar

            if torneo_actual:
                # Obtener todos los partidos del torneo
                partidos_torneo = Partido.objects.filter(torneo=torneo_actual)

                # Calcular estadísticas
                service = EstadisticasEquipoService(equipo_seleccionado, partidos_torneo)
                estadisticas = service.calcular_estadisticas()

        context = {
            'view_name': 'equipo_dashboard',
            'equipos': equipos,
            'equipo_seleccionado': equipo_seleccionado,
            'estadisticas': estadisticas,
            'torneo_actual': torneo_actual,
        }

        return render(request, 'torneoDeportivo/equipo_dashboard.html', context)

    except Exception as e:
        print(f"ERROR en equipo_dashboard: {e}")
        return render(request, 'torneoDeportivo/equipo_dashboard.html', {'error': 'Error al cargar el dashboard'})