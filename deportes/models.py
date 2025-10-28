from django.db import models
# Importación eliminada: from django.contrib.auth.models import User
from django.conf import settings # Necesario para referenciar AUTH_USER_MODEL

class Deporte(models.Model):
    # Campos que definen un deporte
    nombre = models.CharField(max_length=100)
    es_conjunto = models.BooleanField(default=False) # True para conjunto, False para individual
    imagen_url = models.CharField(max_length=255) # URL de la imagen (ruta dentro de static)
    # Nuevo campo para la descripción detallada del deporte
    descripcion = models.TextField(
        default="Información detallada sobre este deporte, objetivos y público objetivo."
    )

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name_plural = "Deportes" # Nombre en el Admin

class HorarioDeporte(models.Model):
    """Modelo para registrar los horarios disponibles de cada deporte."""
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.CASCADE,
        related_name='horarios', # Permite acceder a los horarios desde un objeto Deporte: deporte.horarios.all()
        verbose_name='Deporte'
    )
    dia = models.CharField(
        max_length=20,
        choices=[
            ('Lunes', 'Lunes'),
            ('Martes', 'Martes'),
            ('Miércoles', 'Miércoles'),
            ('Jueves', 'Jueves'),
            ('Viernes', 'Viernes'),
            ('Sábado', 'Sábado'),
            ('Domingo', 'Domingo'),
        ],
        verbose_name='Día de la semana'
    )
    horario = models.CharField(max_length=50, verbose_name='Rango Horario') # Ejemplo: 10:00 - 12:00
    espacio = models.CharField(max_length=100, verbose_name='Espacio / Lugar')
    profesor = models.CharField(max_length=100, verbose_name='Profesor / Entrenador')

    def __str__(self):
        return f'{self.deporte.nombre} - {self.dia} ({self.horario})'

    class Meta:
        verbose_name_plural = "Horarios de Deporte"
        # Ordenamos por día y luego por hora para una mejor visualización
        ordering = ['dia', 'horario']

class InscripcionDeporte(models.Model):
    """Modelo para registrar la inscripción de un estudiante a un horario específico."""

    # CORRECCIÓN CLAVE: Usamos settings.AUTH_USER_MODEL
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, # Referencia a tu modelo de usuario personalizado
        on_delete=models.CASCADE,
        related_name='inscripciones'
    )

    horario = models.ForeignKey(HorarioDeporte, on_delete=models.CASCADE, related_name='inscripciones_horario')

    # Fecha y hora de la inscripción
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)

    # Estado de la actividad (para futuro uso: Completada, Cancelada, Activa)
    estado = models.CharField(max_length=20, default='Activa')

    # Para saber si la actividad ha sido evaluada
    evaluada = models.BooleanField(default=False)

    class Meta:
        # Asegura que un estudiante solo pueda inscribirse una vez por horario
        unique_together = ('estudiante', 'horario')
        verbose_name = "Inscripción a Deporte"
        verbose_name_plural = "Inscripciones a Deportes"

    def __str__(self):
        # Nota: Aquí podemos seguir usando self.estudiante.username
        # porque la relación ya está establecida correctamente.
        return f'{self.estudiante.username} inscrito en {self.horario}'
