from django.db import models
from django.contrib.auth import get_user_model
# Importación eliminada para evitar dependencia circular.

# Obtener el modelo de usuario activo de Django
User = get_user_model()

# Opciones de servicio a evaluar
SERVICIO_CHOICES = [
    ('deportes', 'Deportes'),
    ('psicologia', 'Psicología'),
    ('general', 'General / Bienestar'),
]

# Opciones de calificación (ej: estrellas 1 a 5) - Vuelve a models.py
CALIFICACION_CHOICES = [
    (1, '1 - Muy Malo'),
    (2, '2 - Malo'),
    (3, '3 - Regular'),
    (4, '4 - Bueno'),
    (5, '5 - Excelente'),
]


class Evaluacion(models.Model):
    """Modelo para almacenar las evaluaciones de los usuarios."""

    # Usuario que realiza la evaluación (relación uno a muchos)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='evaluaciones')

    # Servicio evaluado
    servicio = models.CharField(
        max_length=20,
        choices=SERVICIO_CHOICES,
        default='general',
        verbose_name="Servicio Evaluado"
    )

    # Puntuación dada por el usuario
    calificacion = models.IntegerField(
        # Usamos CALIFICACION_CHOICES definido en este archivo.
        choices=CALIFICACION_CHOICES,
        default=5,
        verbose_name="Calificación"
    )

    # Comentario opcional
    comentario = models.TextField(
        blank=True,
        null=True,
        verbose_name="Comentario Adicional"
    )

    # Metadatos
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Evaluación de Servicio"
        verbose_name_plural = "Evaluaciones de Servicios"
        # Ordenar por fecha descendente
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"Evaluación de {self.get_servicio_display()} por {self.usuario.username}"
