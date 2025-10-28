# psu/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone

class ActividadPSU(models.Model):
    """Modelo para registrar actividades de Proyecto Social de Bienestar Universitario (PSU)."""

    # 1. Información General de la Actividad
    nombre_actividad = models.CharField(max_length=150, verbose_name="Nombre de la Actividad")
    fecha = models.DateField(default=timezone.now, verbose_name="Fecha de Realización")
    descripcion = models.TextField(verbose_name="Descripción Detallada")

    # 2. Información del Coordinador/Contacto
    nombre_coordinador = models.CharField(max_length=100, verbose_name="Nombre del Coordinador")
    email_coordinador = models.EmailField(verbose_name="Email del Coordinador")

    # 3. Configuración de Inscripción
    inscripcion_directa = models.BooleanField(
        default=False,
        verbose_name="Permitir inscripción directa",
        help_text="Los estudiantes pueden inscribirse directamente sin contactar al coordinador"
    )
    cupo_maximo = models.PositiveIntegerField(
        default=0,
        verbose_name="Cupo máximo",
        help_text="0 = sin límite"
    )

    # URL de una imagen representativa
    imagen_url = models.CharField(
        max_length=255,
        default="psu/img/default_psu.png",
        verbose_name="URL de Imagen"
    )

    def __str__(self):
        return f'{self.nombre_actividad} ({self.fecha})'

    @property
    def cupos_disponibles(self):
        if self.cupo_maximo == 0:
            return "Ilimitados"
        inscritos = self.inscripciones_actividad.count()
        disponibles = self.cupo_maximo - inscritos
        return max(0, disponibles)

    @property
    def tiene_cupos(self):
        if self.cupo_maximo == 0:
            return True
        return self.inscripciones_actividad.count() < self.cupo_maximo

    class Meta:
        verbose_name = "Actividad PSU"
        verbose_name_plural = "Actividades PSU"
        ordering = ['fecha', 'nombre_actividad']


class InscripcionActividad(models.Model):
    """Modelo para registrar inscripciones de estudiantes a actividades PSU"""
    estudiante = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='inscripciones_psu')
    actividad = models.ForeignKey(ActividadPSU, on_delete=models.CASCADE, related_name='inscripciones_actividad')
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('estudiante', 'actividad')
        verbose_name = "Inscripción PSU"
        verbose_name_plural = "Inscripciones PSU"

    def __str__(self):
        return f'{self.estudiante.username} - {self.actividad.nombre_actividad}'