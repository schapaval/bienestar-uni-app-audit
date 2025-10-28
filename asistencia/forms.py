# asistencia/forms.py
from django import forms
from .models import RegistroAsistencia, QRCodeSession
from django.utils import timezone
from datetime import timedelta

class RegistroAsistenciaForm(forms.ModelForm):
    class Meta:
        model = RegistroAsistencia
        fields = ['estudiante', 'actividad_tipo', 'actividad_id', 'actividad_nombre', 'estado', 'observaciones']
        widgets = {
            'estudiante': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class BusquedaEstudianteForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa el username del estudiante...',
            'autofocus': True
        })
    )

class QRCodeSessionForm(forms.ModelForm):
    duracion_minutos = forms.IntegerField(
        min_value=1,
        max_value=60,
        initial=15,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = QRCodeSession
        fields = ['actividad_tipo', 'actividad_id']

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.codigo_qr = self.generate_qr_code()
        instance.expiracion = timezone.now() + timedelta(minutes=self.cleaned_data['duracion_minutos'])

        if commit:
            instance.save()
        return instance

    def generate_qr_code(self):
        import secrets
        return secrets.token_urlsafe(16)