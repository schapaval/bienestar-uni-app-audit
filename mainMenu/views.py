from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from deportes.models import HorarioDeporte

@login_required
def main_menu_view(request):
    """
    Vista principal del menú. Renderiza la plantilla con noticias, deportes, torneos y actividades CADI.
    """
    try:
        # Obtener todos los horarios de deportes ordenados por día y hora
        horarios_actividades = HorarioDeporte.objects.all().order_by('dia', 'horario')
        
        # Mapear días a números para ordenar correctamente
        dias_orden = {'Lunes': 1, 'Martes': 2, 'Miércoles': 3, 'Jueves': 4, 'Viernes': 5, 'Sábado': 6, 'Domingo': 7}
        
        # Ordenar los horarios manualmente por día
        horarios_ordenados = sorted(
            horarios_actividades,
            key=lambda x: dias_orden.get(x.dia, 8)
        )
        
        # Inicializar variables para torneos
        torneos_con_partidos = []
        torneos_count = 0
        
        # Intentar cargar torneos si existen
        try:
            from torneoDeportivo.models import Torneo, Partido
            torneos = Torneo.objects.all()
            torneos_count = torneos.count()
            
            for torneo in torneos:
                # Obtener el próximo partido de este torneo
                proximo_partido = Partido.objects.filter(
                    torneo=torneo,
                    estado='Programado'
                ).order_by('fecha', 'hora').first()
                
                # Obtener partidos recientes
                partidos_recientes = Partido.objects.filter(
                    torneo=torneo,
                    estado='Finalizado'
                ).order_by('-fecha', '-hora')[:3]
                
                torneos_con_partidos.append({
                    'torneo': torneo,
                    'proximo_partido': proximo_partido,
                    'partidos_recientes': partidos_recientes
                })
        except ImportError:
            print("Advertencia: No se pudo importar los modelos de torneos")
        except Exception as e:
            print(f"Advertencia: Error cargando torneos: {e}")
        
        # Inicializar variables para CADI
        actividades_cadi = []
        cadi_count = 0
        
        # Intentar cargar actividades CADI si existen
        try:
            from cad.models import ActividadCAD, HorarioActividadCAD
            
            actividades_cadi_data = ActividadCAD.objects.all()
            actividades_cadi = []
            
            for actividad in actividades_cadi_data:
                # Obtener todos los horarios de esta actividad
                horarios_actividad = actividad.horarios.all().order_by('dia', 'horario')
                
                if horarios_actividad:  # Solo incluir actividades que tengan horarios
                    # Ordenar horarios por día
                    horarios_ordenados_cadi = sorted(
                        horarios_actividad,
                        key=lambda x: dias_orden.get(x.dia, 8)
                    )
                    
                    actividades_cadi.append({
                        'actividad': actividad,
                        'horarios': horarios_ordenados_cadi,
                        'horarios_count': horarios_actividad.count()
                    })
            
            cadi_count = len(actividades_cadi)
            
        except ImportError:
            print("Advertencia: No se pudo importar los modelos de CADI")
        except Exception as e:
            print(f"Advertencia: Error cargando actividades CADI: {e}")
        
        # Inicializar variables para Noticias
        noticias = []
        noticias_count = 0
        
        # Intentar cargar noticias si existen
        try:
            from news.models import Noticia
            noticias = Noticia.objects.filter(activa=True).order_by('-fecha_creacion')[:6]
            noticias_count = noticias.count()
        except ImportError:
            print("Advertencia: No se pudo importar los modelos de noticias")
        except Exception as e:
            print(f"Advertencia: Error cargando noticias: {e}")
        
        context = {
            'noticias': noticias,
            'noticias_count': noticias_count,
            'actividades': horarios_ordenados,
            'torneos_con_partidos': torneos_con_partidos,
            'torneos_count': torneos_count,
            'actividades_cadi': actividades_cadi,
            'cadi_count': cadi_count
        }
        
        return render(request, 'mainMenu/index.html', context)
        
    except Exception as e:
        # En caso de error general, mostrar página básica
        print(f"Error en main_menu_view: {e}")
        context = {
            'noticias': [],
            'noticias_count': 0,
            'actividades': [],
            'torneos_con_partidos': [],
            'torneos_count': 0,
            'actividades_cadi': [],
            'cadi_count': 0
        }
        return render(request, 'mainMenu/index.html', context)