from django import forms
from .models import CupoCita, Psicologo
from users.models import Usuario
from django.utils import timezone

class CupoCitaForm(forms.ModelForm):
    class Meta:
        model = CupoCita
        fields = ['psicologo', 'dia', 'horario']
        widgets = {
            'dia': forms.DateInput(attrs={'type': 'date', 'min': timezone.now().date()}),
            'horario': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        # Filtrar psicólogos disponibles
        self.fields['psicologo'].queryset = Psicologo.objects.all()

        # Si es psicólogo, solo puede crear citas para sí mismo
        if self.request and self.request.user.es_psicologo():
            try:
                psicologo_perfil = self.request.user.psicologoperfil
                psicologo = Psicologo.objects.get(usuario=self.request.user)
                self.fields['psicologo'].queryset = Psicologo.objects.filter(id=psicologo.id)
                self.fields['psicologo'].initial = psicologo
                self.fields['psicologo'].disabled = True
            except (Psicologo.DoesNotExist, AttributeError):
                pass

class PsicologoForm(forms.ModelForm):
    class Meta:
        model = Psicologo
        fields = ['usuario', 'especialidad', 'imagen_url']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostrar usuarios que sean psicólogos
        self.fields['usuario'].queryset = Usuario.objects.filter(tipo_usuario='psicologo')