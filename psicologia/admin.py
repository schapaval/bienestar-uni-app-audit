from django.contrib import admin
from .models import Psicologo, CupoCita

@admin.register(Psicologo)
class PsicologoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'especialidad')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name')

@admin.register(CupoCita)
class CupoCitaAdmin(admin.ModelAdmin):
    list_display = ('psicologo', 'dia', 'horario', 'reservado', 'estudiante', 'creado_por')
    list_filter = ('reservado', 'dia', 'psicologo')
    search_fields = ('psicologo__usuario__username', 'estudiante__username')