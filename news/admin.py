from django.contrib import admin
from .models import Noticia

@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'autor', 'fecha_creacion', 'activa', 'tiene_imagen']
    list_filter = ['fecha_creacion', 'activa', 'autor']
    search_fields = ['titulo', 'descripcion', 'autor__username']
    list_editable = ['activa']
    fieldsets = (
        ('Información Principal', {
            'fields': ('titulo', 'descripcion', 'autor')
        }),
        ('Imagen', {
            'fields': ('imagen_url',),
            'description': 'URL completa de la imagen web (ej: https://ejemplo.com/imagen.jpg)'
        }),
        ('Estado', {
            'fields': ('activa',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.autor = request.user
        super().save_model(request, obj, form, change)