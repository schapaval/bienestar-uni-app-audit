from django.db import models
from django.utils.text import slugify

class Equipo(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    logo_url = models.CharField(max_length=255, blank=True, null=True) # Ruta estática del logo

    def __str__(self):
        return self.nombre

class Participante(models.Model):
    """Representa a un jugador o miembro del equipo."""
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100)
    foto_url = models.CharField(max_length=255, blank=True, null=True) # URL de la foto del jugador

    def __str__(self):
        return f"{self.nombre} ({self.equipo.nombre})"

class Torneo(models.Model):
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    etapa_actual = models.CharField(max_length=50, default="Fase de Grupos")

    # NUEVOS CAMPOS PARA FECHAS
    fecha_inicio_inscripcion = models.DateField(null=True, blank=True, verbose_name="Fecha inicio inscripción")
    fecha_fin_inscripcion = models.DateField(null=True, blank=True, verbose_name="Fecha fin inscripción")
    fecha_inicio_torneo = models.DateField(null=True, blank=True, verbose_name="Fecha inicio torneo")
    fecha_fin_torneo = models.DateField(null=True, blank=True, verbose_name="Fecha fin torneo")

    # Campo para estado automático basado en fechas
    ESTADO_TORNEO_CHOICES = [
        ('inscripciones_abiertas', 'Inscripciones Abiertas'),
        ('inscripciones_cerradas', 'Inscripciones Cerradas'),
        ('en_progreso', 'En Progreso'),
        ('finalizado', 'Finalizado'),
        ('cancelado', 'Cancelado'),
    ]
    estado_automatico = models.CharField(
        max_length=30,
        choices=ESTADO_TORNEO_CHOICES,
        default='inscripciones_abiertas',
        verbose_name="Estado automático"
    )

    def save(self, *args, **kwargs):
        # Genera el slug automáticamente antes de guardar
        if not self.slug:
            self.slug = slugify(self.nombre)

        # Calcula el estado automático basado en fechas
        self.actualizar_estado_automatico()

        super().save(*args, **kwargs)

    def actualizar_estado_automatico(self):
        """Actualiza el estado automático basado en las fechas actuales."""
        from django.utils import timezone
        hoy = timezone.now().date()

        if self.fecha_inicio_inscripcion and self.fecha_fin_inscripcion:
            if hoy < self.fecha_inicio_inscripcion:
                self.estado_automatico = 'inscripciones_cerradas'
            elif self.fecha_inicio_inscripcion <= hoy <= self.fecha_fin_inscripcion:
                self.estado_automatico = 'inscripciones_abiertas'
            elif hoy > self.fecha_fin_inscripcion:
                if self.fecha_inicio_torneo and hoy < self.fecha_inicio_torneo:
                    self.estado_automatico = 'inscripciones_cerradas'
                elif self.fecha_inicio_torneo and self.fecha_inicio_torneo <= hoy:
                    if self.fecha_fin_torneo and hoy > self.fecha_fin_torneo:
                        self.estado_automatico = 'finalizado'
                    else:
                        self.estado_automatico = 'en_progreso'
                else:
                    self.estado_automatico = 'inscripciones_cerradas'
        else:
            # Si no hay fechas definidas, mantener estado por defecto
            self.estado_automatico = 'inscripciones_abiertas'

    def get_estado_display_automatico(self):
        """Retorna el display del estado automático."""
        return dict(self.ESTADO_TORNEO_CHOICES).get(self.estado_automatico, 'Desconocido')

    def esta_inscripciones_abiertas(self):
        """Verifica si las inscripciones están abiertas."""
        from django.utils import timezone
        hoy = timezone.now().date()

        if self.fecha_inicio_inscripcion and self.fecha_fin_inscripcion:
            return self.fecha_inicio_inscripcion <= hoy <= self.fecha_fin_inscripcion
        return True  # Por defecto, si no hay fechas definidas

    def __str__(self):
        return self.nombre

class Partido(models.Model):
    # Opciones para el estado del partido
    ESTADO_CHOICES = [
        ('Programado', 'Programado'),
        ('En Curso', 'En Curso'),
        ('Finalizado', 'Finalizado'),
        ('Postpuesto', 'Postpuesto'),
    ]

    # Opciones para la fase
    FASE_CHOICES = [
        ('Fase de Grupos', 'Fase de Grupos'),
        ('32avos de final', '32avos de final'),
        ('16avos de final', '16avos de final'),
        ('8vos de final', '8vos de final'),
        ('Cuartos de final', 'Cuartos de final'),
        ('Semifinal', 'Semifinal'),
        ('Final', 'Final'),
    ]

    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE)
    equipo_local = models.ForeignKey(Equipo, related_name='partidos_local', on_delete=models.CASCADE)
    equipo_visitante = models.ForeignKey(Equipo, related_name='partidos_visitante', on_delete=models.CASCADE)
    fecha = models.DateField()
    hora = models.TimeField(null=True, blank=True)
    grupo = models.CharField(max_length=50, blank=True, null=True)
    fase = models.CharField(max_length=50, choices=FASE_CHOICES, default='Fase de Grupos')
    marcador_local = models.PositiveSmallIntegerField(null=True, blank=True)
    marcador_visitante = models.PositiveSmallIntegerField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='Programado')

    class Meta:
        verbose_name_plural = "Partidos"
        ordering = ['fecha', 'hora']

    def __str__(self):
        return f"{self.equipo_local} vs {self.equipo_visitante} - {self.fase}"

class EventoPartido(models.Model):
    """Registra una acción específica dentro de un partido (Gol, Tarjeta, etc.)."""

    TIPO_EVENTO_CHOICES = [
        ('Gol', 'Gol'),
        ('Asistencia', 'Asistencia'),
        ('Amarilla', 'Tarjeta Amarilla'),
        ('Roja', 'Tarjeta Roja'),
    ]

    partido = models.ForeignKey(Partido, on_delete=models.CASCADE)
    # Participante que realiza la acción (ej: anota el gol)
    participante = models.ForeignKey(Participante, on_delete=models.CASCADE, related_name='eventos_realizados')
    tipo = models.CharField(max_length=20, choices=TIPO_EVENTO_CHOICES)
    minuto = models.PositiveSmallIntegerField(null=True, blank=True) # Minuto del partido en que ocurrió

    # Campo opcional para el asistente, si el evento es un Gol
    asistencia = models.ForeignKey(
        Participante,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='asistencias_dadas'
    )

    def __str__(self):
        return f"{self.get_tipo_display()} de {self.participante.nombre} en {self.partido}"
