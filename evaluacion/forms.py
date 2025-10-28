from django import forms
# Importamos la clase Evaluacion y las opciones de CALIFICACION_CHOICES desde models.py
from .models import Evaluacion, CALIFICACION_CHOICES


class EvaluacionForm(forms.ModelForm):
    """Formulario basado en el modelo Evaluacion para la entrada de datos."""

    # Usamos un widget de radio para la calificación para una mejor UI (ej: estrellas)
    calificacion = forms.ChoiceField(
        # Hacemos el campo NO requerido para evitar fallos de validación con RadioSelect
        # El valor se maneja en el modelo mediante default=5 si no se envía,
        # pero es crucial para permitir que el widget de radio funcione correctamente
        required=False,
        choices=CALIFICACION_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'rating-radio'}),
        initial=5, # Aseguramos que el valor inicial sea 5
        label="¿Qué tan satisfecho estás con el servicio?"
    )

    class Meta:
        model = Evaluacion
        # Excluimos 'usuario' y 'fecha_creacion' ya que se llenan automáticamente
        fields = ['servicio', 'calificacion', 'comentario']

        widgets = {
            'servicio': forms.Select(attrs={'class': 'form-select'}),
            'comentario': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 4,
                'placeholder': '¿Tienes algún comentario o sugerencia? (Opcional)'
            }),
        }

        labels = {
            'servicio': 'Selecciona el servicio que deseas evaluar:',
            'comentario': 'Comentario:'
        }
