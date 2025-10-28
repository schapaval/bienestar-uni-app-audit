from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()

# Opciones de Tipo de Actividad (para usar en el Perfil)
TIPO_ACTIVIDAD_CHOICES = [
    ('deportes', 'Deportes'),
    ('psicologia', 'Psicología'),
    ('general', 'General / Bienestar'),
]

class Actividad(models.Model):
    """Modelo para las actividades creadas por profesores/gestores."""

    # Usuario que crea la actividad (debe ser un gestor/staff)
    creador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='actividades_creadas',
        verbose_name='Creador'
    )

    nombre = models.CharField(max_length=150, verbose_name='Nombre de la Actividad')
    descripcion = models.TextField(verbose_name='Descripción Detallada')

    tipo = models.CharField(
        max_length=20,
        choices=TIPO_ACTIVIDAD_CHOICES,
        default='general',
        verbose_name="Tipo de Servicio"
    )

    fecha_hora_inicio = models.DateTimeField(verbose_name='Inicio')
    fecha_hora_fin = models.DateTimeField(verbose_name='Fin')
    lugar = models.CharField(max_length=100, verbose_name='Lugar')
    capacidad_maxima = models.IntegerField(default=30, verbose_name='Capacidad Máxima')

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Actividad de Bienestar"
        verbose_name_plural = "Actividades de Bienestar"
        ordering = ['fecha_hora_inicio']

    def __str__(self):
        return f'{self.nombre} ({self.tipo})'

    def get_inscritos_count(self):
        """Retorna el número de inscritos. Se usará un modelo de inscripción simulado aquí."""
        # Nota: En un proyecto real, se consultaría el modelo InscripcionActividad
        return 0
