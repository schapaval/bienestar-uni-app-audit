# calendario/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class EventoPersonal(models.Model):
    """Modelo para eventos personales creados por el estudiante"""

    TIPO_EVENTO_CHOICES = [
        ('academico', 'Académico'),
        ('personal', 'Personal'),
        ('trabajo', 'Trabajo'),
        ('recordatorio', 'Recordatorio'),
        ('otros', 'Otros'),
    ]

    PRIORIDAD_CHOICES = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
    ]

    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='eventos_personales'
    )

    titulo = models.CharField(max_length=200, verbose_name="Título del evento")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_EVENTO_CHOICES,
        default='academico',
        verbose_name="Tipo de evento"
    )
    prioridad = models.CharField(
        max_length=10,
        choices=PRIORIDAD_CHOICES,
        default='media',
        verbose_name="Prioridad"
    )

    # Fechas y horarios
    fecha_inicio = models.DateField(verbose_name="Fecha de inicio")
    fecha_fin = models.DateField(verbose_name="Fecha de fin", null=True, blank=True)
    hora_inicio = models.TimeField(verbose_name="Hora de inicio", null=True, blank=True)
    hora_fin = models.TimeField(verbose_name="Hora de fin", null=True, blank=True)

    # Repetición
    repeticion = models.CharField(
        max_length=20,
        choices=[
            ('ninguna', 'No repetir'),
            ('diaria', 'Diariamente'),
            ('semanal', 'Semanalmente'),
            ('mensual', 'Mensualmente'),
            ('anual', 'Anualmente'),
        ],
        default='ninguna',
        verbose_name="Repetición"
    )

    # Metadata
    todo_el_dia = models.BooleanField(default=False, verbose_name="Todo el día")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Evento Personal"
        verbose_name_plural = "Eventos Personales"
        ordering = ['fecha_inicio', 'hora_inicio']

    def __str__(self):
        return f"{self.titulo} - {self.estudiante.username}"

    def get_absolute_url(self):
        """URL para ver el detalle del evento (opcional)"""
        from django.urls import reverse
        return reverse('calendario:calendario_principal')

    @property
    def es_evento_recurrente(self):
        return self.repeticion != 'ninguna'

    @property
    def color_evento(self):
        """Asigna colores según el tipo de evento"""
        colores = {
            'academico': '#e9683b',  # Naranja ICESI
            'personal': '#4cb979',   # Verde ICESI
            'trabajo': '#5454e9',    # Azul ICESI
            'recordatorio': '#865cf0', # Morado ICESI
            'otros': '#88898c',      # Gris 1
        }
        return colores.get(self.tipo, '#5454e9')

class ConfiguracionCalendario(models.Model):
    """Configuración personal del calendario por usuario"""

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='configuracion_calendario'
    )

    # Vistas preferidas
    vista_por_defecto = models.CharField(
        max_length=10,
        choices=[
            ('mes', 'Vista Mensual'),
            ('semana', 'Vista Semanal'),
            ('dia', 'Vista Diaria'),
            ('agenda', 'Vista Agenda'),
        ],
        default='mes',
        verbose_name="Vista por defecto"
    )

    # Filtros
    mostrar_deportes = models.BooleanField(default=True, verbose_name="Mostrar actividades deportivas")
    mostrar_psicologia = models.BooleanField(default=True, verbose_name="Mostrar citas psicológicas")
    mostrar_psu = models.BooleanField(default=True, verbose_name="Mostrar actividades PSU")
    mostrar_cad = models.BooleanField(default=True, verbose_name="Mostrar actividades CAD")
    mostrar_personales = models.BooleanField(default=True, verbose_name="Mostrar eventos personales")

    # Configuración de horas
    hora_inicio_dia = models.TimeField(default='08:00', verbose_name="Hora de inicio del día")
    hora_fin_dia = models.TimeField(default='20:00', verbose_name="Hora de fin del día")

    # Notificaciones
    notificaciones_activas = models.BooleanField(default=True, verbose_name="Notificaciones activas")
    recordatorio_eventos = models.IntegerField(
        default=30,
        validators=[MinValueValidator(0), MaxValueValidator(1440)],
        verbose_name="Recordatorio (minutos antes)"
    )

    class Meta:
        verbose_name = "Configuración de Calendario"
        verbose_name_plural = "Configuraciones de Calendario"

    def __str__(self):
        return f"Configuración de {self.usuario.username}"