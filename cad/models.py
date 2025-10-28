from django.db import models
from django.conf import settings
from datetime import time

# --- Constantes para CHOICES ---
TIPO_ACTIVIDAD_CHOICES = [
    ('Artistica', 'Artística'),
    ('Deportiva', 'Deportiva'),
    ('Otro', 'Otro / Taller'),
]

DIA_CHOICES = [
    ('Lunes', 'Lunes'),
    ('Martes', 'Martes'),
    ('Miércoles', 'Miércoles'),
    ('Jueves', 'Jueves'),
    ('Viernes', 'Viernes'),
    ('Sábado', 'Sábado'),
    ('Domingo', 'Domingo'),
]
# ------------------------------

class ActividadCAD(models.Model):
    """Modelo para las actividades ofrecidas por el Centro Artístico Deportivo (CAD)."""
    # Usamos las constantes definidas arriba
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_ACTIVIDAD_CHOICES,
        default='Otro',
        verbose_name="Tipo de Actividad"
    )
    # ... (Otros campos)
    nombre = models.CharField(max_length=150, verbose_name="Nombre de la Actividad")
    descripcion = models.TextField(
        default="Descripción detallada de la actividad, objetivos y a quién está dirigida."
    )
    imagen_url = models.CharField(
        max_length=255,
        verbose_name="Ruta de Imagen (static)"
    )

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Actividad CAD"
        verbose_name_plural = "Actividades CAD"
        ordering = ['nombre']

class HorarioActividadCAD(models.Model):
    """Modelo para registrar los horarios disponibles de cada actividad CAD."""

    actividad = models.ForeignKey(
        ActividadCAD,
        on_delete=models.CASCADE,
        related_name='horarios',
        verbose_name='Actividad'
    )
    dia = models.CharField(
        max_length=20,
        choices=DIA_CHOICES, # Usamos la constante definida arriba
        verbose_name='Día de la semana'
    )
    horario = models.CharField(max_length=50, verbose_name='Rango Horario') # Ejemplo: 10:00 - 12:00
    espacio = models.CharField(max_length=100, verbose_name='Espacio / Lugar')
    profesor = models.CharField(max_length=100, verbose_name='Profesor / Instructor')

    def __str__(self):
        return f'{self.actividad.nombre} - {self.dia} ({self.horario})'

    class Meta:
        verbose_name = "Horario CAD"
        verbose_name_plural = "Horarios CAD"
        ordering = ['dia', 'horario']

class InscripcionCAD(models.Model):
    """Modelo para registrar la inscripción de un estudiante a un horario de CAD."""

    # Referencia a tu modelo de usuario personalizado
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='inscripciones_cad'
    )

    horario = models.ForeignKey(
        HorarioActividadCAD,
        on_delete=models.CASCADE,
        related_name='inscripciones_horario_cad'
    )

    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, default='Activa')
    evaluada = models.BooleanField(default=False)

    class Meta:
        # Asegura que un estudiante solo pueda inscribirse una vez por horario
        unique_together = ('estudiante', 'horario')
        verbose_name = "Inscripción a CAD"
        verbose_name_plural = "Inscripciones a CAD"

    def __str__(self):
        return f'{self.estudiante.username} inscrito en {self.horario.actividad.nombre}'
