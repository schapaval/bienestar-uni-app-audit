# analitica/models.py
from django.db import models
from django.utils import timezone

class ReportePopularidad(models.Model):
    """Cache para reportes de popularidad"""
    tipo_actividad = models.CharField(max_length=50)  # 'deporte', 'psu', 'cad'
    actividad_id = models.PositiveIntegerField()
    actividad_nombre = models.CharField(max_length=200)
    total_inscritos = models.PositiveIntegerField()
    fecha_generacion = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['tipo_actividad', '-total_inscritos']),
        ]

    def __str__(self):
        return f"{self.actividad_nombre} - {self.total_inscritos} inscritos"