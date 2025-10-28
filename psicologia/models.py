from django.db import models
from users.models import Usuario
from django.utils import timezone

class Psicologo(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='psicologo_perfil')
    especialidad = models.CharField(max_length=200, blank=True)
    imagen_url = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.usuario.get_full_name() or self.usuario.username

    @property
    def nombre(self):
        return self.usuario.get_full_name() or self.usuario.username

class CupoCita(models.Model):
    psicologo = models.ForeignKey(Psicologo, on_delete=models.CASCADE, related_name='cupos')
    dia = models.DateField()
    horario = models.CharField(max_length=100)
    reservado = models.BooleanField(default=False)
    estudiante = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='citas_psicologia')
    creado_por = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='citas_creadas')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cita con {self.psicologo.nombre} el {self.dia} a las {self.horario}"

    class Meta:
        verbose_name_plural = "Cupos de Cita"
        ordering = ['dia', 'horario']