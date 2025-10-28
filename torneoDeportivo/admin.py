from django.contrib import admin
from .models import Equipo, Torneo, Partido, Participante, EventoPartido

# Define cómo se ve el modelo Partido en el Admin
class PartidoAdmin(admin.ModelAdmin):
    # Campos que se muestran en la lista de partidos
    list_display = ('torneo', 'fecha', 'hora', 'fase', 'grupo', 'equipo_local', 'equipo_visitante', 'estado')
    # Campos que se pueden usar para filtrar la lista
    list_filter = ('torneo', 'fase', 'fecha', 'grupo', 'estado')
    # Campos para buscar
    search_fields = ('equipo_local__nombre', 'equipo_visitante__nombre', 'grupo', 'fase')

    # Campos que aparecen en la página de edición/creación del partido
    # Asegúrate de incluir 'fase' aquí
    fields = (
        'torneo',
        'fase',  # Nuevo campo
        'fecha',
        'hora',
        'grupo',
        'equipo_local',
        'equipo_visitante',
        'marcador_local',
        'marcador_visitante',
        'estado'
    )

# Registra los modelos
admin.site.register(Torneo)
admin.site.register(Equipo)
admin.site.register(Partido, PartidoAdmin)
admin.site.register(Participante) # Nuevo
admin.site.register(EventoPartido) # Nuevo
