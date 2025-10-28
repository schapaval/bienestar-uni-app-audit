from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    TIPO_USUARIO = [
        ('estudiante', 'Estudiante'),
        ('colaborador', 'Colaborador'),
        ('psicologo', 'Psicólogo'),
    ]
    
    # Asegúrate de que el email sea único
    email = models.EmailField(unique=True)
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO)

    def __str__(self):
        return f"{self.username} ({self.get_tipo_usuario_display()})"

    def es_estudiante(self):
        return self.tipo_usuario == 'estudiante'

    def es_colaborador(self):
        return self.tipo_usuario == 'colaborador'

    def es_psicologo(self):
        return self.tipo_usuario == 'psicologo'

class EstudiantePerfil(models.Model):
    user = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='estudianteperfil')
    career = models.CharField(max_length=100)
    semester = models.IntegerField()
    deportes = models.ManyToManyField('deportes.Deporte', blank=True)

    def __str__(self):
        return f"Perfil de {self.user.username}"

class ColaboradorPerfil(models.Model):
    user = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='colaboradorperfil')
    attribute = models.CharField(max_length=100)

    def __str__(self):
        return f"Perfil de {self.user.username}"

class PsicologoPerfil(models.Model):
    user = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='psicologoperfil')
    attribute = models.CharField(max_length=100)

    def __str__(self):
        return f"Perfil de {self.user.username}"