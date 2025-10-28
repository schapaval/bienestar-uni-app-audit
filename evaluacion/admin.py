from django.contrib import admin
from .models import Evaluacion

@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'servicio', 'calificacion', 'fecha_creacion')
    list_filter = ('servicio', 'calificacion')
    search_fields = ('usuario__username', 'comentario')
    date_hierarchy = 'fecha_creacion'
