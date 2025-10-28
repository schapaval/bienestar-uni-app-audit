from django.db import models

class Actividad(models.Model):
    CATEGORIA_CHOICES = [("arte","Arte"), ("deporte","Deporte")]
    titulo = models.CharField(max_length=120)
    descripcion = models.TextField(max_length=400)
    categoria = models.CharField(max_length=20, choices=CATEGORIA_CHOICES)
    lugar = models.CharField(max_length=120)
    inicio = models.DateTimeField()
    publicada = models.BooleanField(default=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["inicio"]

    def __str__(self):
        return f"{self.titulo} ({self.get_categoria_display()})"
