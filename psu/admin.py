# psu/admin.py
from django.contrib import admin
from .models import ActividadPSU, InscripcionActividad

class InscripcionActividadInline(admin.TabularInline):
    model = InscripcionActividad
    extra = 0
    readonly_fields = ['fecha_inscripcion']
    can_delete = True

@admin.register(ActividadPSU)
class ActividadPSUAdmin(admin.ModelAdmin):
    list_display = ['nombre_actividad', 'fecha', 'inscripcion_directa', 'cupo_maximo', 'cupos_disponibles']
    list_filter = ['inscripcion_directa', 'fecha']
    search_fields = ['nombre_actividad', 'nombre_coordinador']
    inlines = [InscripcionActividadInline]
    fieldsets = [
        ('Información General', {
            'fields': ['nombre_actividad', 'fecha', 'descripcion', 'imagen_url']
        }),
        ('Información de Contacto', {
            'fields': ['nombre_coordinador', 'email_coordinador']
        }),
        ('Configuración de Inscripción', {
            'fields': ['inscripcion_directa', 'cupo_maximo'],
            'classes': ['collapse']
        }),
    ]

@admin.register(InscripcionActividad)
class InscripcionActividadAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'actividad', 'fecha_inscripcion']
    list_filter = ['actividad', 'fecha_inscripcion']
    search_fields = ['estudiante__username', 'actividad__nombre_actividad']