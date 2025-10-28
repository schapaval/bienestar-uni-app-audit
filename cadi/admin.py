from django.contrib import admin
from .models import Actividad

@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ("titulo", "categoria", "lugar", "inicio", "publicada")
    list_filter = ("categoria", "publicada")
    search_fields = ("titulo", "descripcion", "lugar")
