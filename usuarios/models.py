from django.db import models
from django.conf import settings # Necesario para referenciar AUTH_USER_MODEL

class Perfil(models.Model):
    """Modelo de extensión para el usuario (estudiante) predeterminado de Django."""

    # CORRECCIÓN CLAVE: Usamos settings.AUTH_USER_MODEL
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil' # Permite acceder al perfil desde user.perfil
    )

    CARRERA_CHOICES = [
        ('ING_SIS', 'Ingeniería de Sistemas'),
        ('ADM_EM', 'Administración de Empresas'),
        ('ECON', 'Economía'),
        ('DER', 'Derecho'),
        ('MED', 'Medicina'),
        # Añade más carreras según necesites
        ('OTRO', 'Otra carrera / No aplica')
    ]

    carrera = models.CharField(
        max_length=50,
        choices=CARRERA_CHOICES,
        default='OTRO'
    )





    def __str__(self):
        return f'Perfil de {self.user.username}'

    class Meta:
        verbose_name_plural = "Perfiles de Usuario"
