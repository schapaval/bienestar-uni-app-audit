# asistencia/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class RegistroAsistencia(models.Model):
    ESTADOS_ASISTENCIA = [
        ('presente', 'Presente'),
        ('ausente', 'Ausente'),
        ('justificado', 'Justificado'),
        ('tardanza', 'Tardanza'),
    ]

    # CAMPOS DEL MODELO (deben ir primero)
    estudiante = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'tipo_usuario': 'estudiante'})
    actividad_tipo = models.CharField(max_length=50)  # 'deporte', 'psicologia', 'psu', 'cad'
    actividad_id = models.PositiveIntegerField()  # ID de la actividad específica
    actividad_nombre = models.CharField(max_length=200)
    fecha = models.DateField(default=timezone.now)
    hora_registro = models.TimeField(default=timezone.now)
    estado = models.CharField(max_length=20, choices=ESTADOS_ASISTENCIA, default='presente')
    registrado_por = models.ForeignKey(User, on_delete=models.CASCADE, related_name='asistencias_registradas')
    observaciones = models.TextField(blank=True)

    # MÉTODOS PROPERTY (deben ir después de los campos, con indentación correcta)
    @property
    def es_presente(self):
        return self.estado == 'presente'

    @property
    def es_ausente(self):
        return self.estado == 'ausente'

    @property
    def es_justificado(self):
        return self.estado == 'justificado'

    @property
    def es_tardanza(self):
        return self.estado == 'tardanza'

    class Meta:
        unique_together = ['estudiante', 'actividad_tipo', 'actividad_id', 'fecha']
        ordering = ['-fecha', '-hora_registro']
        indexes = [
            models.Index(fields=['actividad_tipo', 'actividad_id']),
            models.Index(fields=['fecha', 'actividad_tipo']),
        ]

    def __str__(self):
        return f"{self.estudiante.username} - {self.actividad_nombre} - {self.fecha}"

class QRCodeSession(models.Model):
    """Sesión temporal para registro de asistencia por QR"""
    colaborador = models.ForeignKey(User, on_delete=models.CASCADE)
    actividad_tipo = models.CharField(max_length=50)
    actividad_id = models.PositiveIntegerField()
    codigo_qr = models.CharField(max_length=100, unique=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    expiracion = models.DateTimeField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"QR {self.codigo_qr} - {self.colaborador.username}"