from django.contrib import admin
from .models import ActividadCAD, HorarioActividadCAD, InscripcionCAD

# 1. Administración para HorarioActividadCAD (Inline)
# Esto permite crear y editar horarios directamente al editar la actividad.
class HorarioActividadCADInline(admin.TabularInline):
    """Permite administrar horarios directamente desde la ActividadCAD."""
    model = HorarioActividadCAD
    extra = 1 # Número de formularios extra vacíos
    fields = ['dia', 'horario', 'espacio', 'profesor']

# 2. Administración para ActividadCAD
@admin.register(ActividadCAD)
class ActividadCADAdmin(admin.ModelAdmin):
    """Personaliza la vista de ActividadCAD en el Admin."""
    list_display = ('nombre', 'tipo', 'imagen_url', 'horarios_count')
    list_filter = ('tipo',)
    search_fields = ('nombre', 'descripcion')
    inlines = [HorarioActividadCADInline] # Usamos el inline definido arriba

    def horarios_count(self, obj):
        """Muestra el número de horarios asociados a la actividad."""
        return obj.horarios.count()
    horarios_count.short_description = 'Total Horarios'


# 3. Administración para HorarioActividadCAD
@admin.register(HorarioActividadCAD)
class HorarioActividadCADAdmin(admin.ModelAdmin):
    """Personaliza la vista de HorarioActividadCAD en el Admin."""
    list_display = ('actividad', 'dia', 'horario', 'profesor', 'espacio')
    list_filter = ('actividad__tipo', 'dia')
    search_fields = ('actividad__nombre', 'profesor', 'espacio')
    # Permite ordenar por actividad, día y horario
    ordering = ('actividad__nombre', 'dia', 'horario')


# 4. Administración para InscripcionCAD
@admin.register(InscripcionCAD)
class InscripcionCADAdmin(admin.ModelAdmin):
    """Personaliza la vista de InscripcionCAD en el Admin."""
    list_display = ('estudiante', 'actividad_nombre', 'dia_horario', 'fecha_inscripcion', 'estado')
    list_filter = ('estado', 'horario__actividad__tipo', 'horario__dia')
    search_fields = ('estudiante__username', 'horario__actividad__nombre')

    # Campos calculados para mejor visualización
    def actividad_nombre(self, obj):
        return obj.horario.actividad.nombre
    actividad_nombre.short_description = 'Actividad'

    def dia_horario(self, obj):
        return f"{obj.horario.dia} ({obj.horario.horario})"
    dia_horario.short_description = 'Día y Hora'

    # Ordenar por fecha de inscripción por defecto
    ordering = ('-fecha_inscripcion',)
