from django.db import models
from django.conf import settings

class Noticia(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título")
    descripcion = models.TextField(verbose_name="Descripción")
    imagen_url = models.URLField(
        max_length=500,
        verbose_name="URL de la Imagen",
        blank=True,
        null=True,
        help_text="URL completa de la imagen (ej: 'https://ejemplo.com/imagen.jpg')"
    )
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        verbose_name="Autor"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de actualización")
    activa = models.BooleanField(default=True, verbose_name="Activa")
    
    class Meta:
        verbose_name = "Noticia"
        verbose_name_plural = "Noticias"
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return self.titulo
    
    @property
    def tiene_imagen(self):
        return bool(self.imagen_url)