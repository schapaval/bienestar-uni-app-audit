# notifications/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Notificacion(models.Model):
    TIPO_CHOICES = [
        ('deporte', 'Deporte'),
        ('psicologia', 'Psicología'),
        ('psu', 'PSU'),
        ('cad', 'CAD'),
        ('sistema', 'Sistema'),
    ]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notificaciones')
    titulo = models.CharField(max_length=200)
    mensaje = models.TextField(blank=True)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='sistema')
    fecha_creacion = models.DateTimeField(default=timezone.now)
    leida = models.BooleanField(default=False)
    actividad_id = models.PositiveIntegerField(null=True, blank=True)
    actividad_tipo = models.CharField(max_length=50, blank=True)
    
    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name_plural = "Notificaciones"
    
    def __str__(self):
        return f"{self.titulo} - {self.usuario.username}"