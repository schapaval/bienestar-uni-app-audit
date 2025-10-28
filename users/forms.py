from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario
from .factories import StudentCreator, CollaboratorCreator, PsicologoCreator

# Formulario genérico de usuario
class UsuarioBaseForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError("Este email ya está registrado.")
        return email

# Formulario para registrar estudiantes
class StudentRegistrationForm(UsuarioBaseForm):
    career = forms.CharField(
        max_length=100, 
        required=True,
        label="Carrera",
        widget=forms.TextInput(attrs={'placeholder': 'Ingresa tu carrera'})
    )
    semester = forms.IntegerField(
        required=True,
        label="Semestre",
        min_value=1,
        max_value=20,
        widget=forms.NumberInput(attrs={'placeholder': 'Número de semestre'})
    )

    class Meta(UsuarioBaseForm.Meta):
        fields = UsuarioBaseForm.Meta.fields + ('career', 'semester')

    def save(self, commit=True):
        try:
            data = self.cleaned_data
            user = StudentCreator.create_user(
                username=data['username'],
                password=data['password1'],  # La factory se encarga de encriptarla
                email=data['email'],
                career=data['career'],
                semester=data['semester']
            )
            return user
        except Exception as e:
            # Si hay error con la factory, usar el método tradicional
            user = super().save(commit=False)
            user.email = data['email']
            user.tipo_usuario = 'estudiante'
            if commit:
                user.save()
                # Crear perfil manualmente
                from .models import EstudiantePerfil
                EstudiantePerfil.objects.create(
                    user=user,
                    career=data['career'],
                    semester=data['semester']
                )
            return user

# Formulario para registrar colaboradores
class CollaboratorRegistrationForm(UsuarioBaseForm):
    attribute = forms.CharField(
        max_length=100, 
        required=True,
        label="Atributo",
        widget=forms.TextInput(attrs={'placeholder': 'Especifica tu atributo'})
    )

    class Meta(UsuarioBaseForm.Meta):
        fields = UsuarioBaseForm.Meta.fields + ('attribute',)

    def save(self, commit=True):
        try:
            data = self.cleaned_data
            user = CollaboratorCreator.create_user(
                username=data['username'],
                password=data['password1'],
                email=data['email'],
                attribute=data['attribute']
            )
            return user
        except Exception as e:
            # Fallback manual
            user = super().save(commit=False)
            user.email = data['email']
            user.tipo_usuario = 'colaborador'
            if commit:
                user.save()
                from .models import ColaboradorPerfil
                ColaboradorPerfil.objects.create(
                    user=user,
                    attribute=data['attribute']
                )
            return user

# Formulario para registrar psicólogos
class PsicologoRegistrationForm(UsuarioBaseForm):
    attribute = forms.CharField(
        max_length=100, 
        required=True,
        label="Atributo",
        widget=forms.TextInput(attrs={'placeholder': 'Especifica tu atributo'})
    )

    class Meta(UsuarioBaseForm.Meta):
        fields = UsuarioBaseForm.Meta.fields + ('attribute',)

    def save(self, commit=True):
        try:
            data = self.cleaned_data
            user = PsicologoCreator.create_user(
                username=data['username'],
                password=data['password1'],
                email=data['email'],
                attribute=data['attribute']
            )
            return user
        except Exception as e:
            # Fallback manual
            user = super().save(commit=False)
            user.email = data['email']
            user.tipo_usuario = 'psicologo'
            if commit:
                user.save()
                from .models import PsicologoPerfil
                PsicologoPerfil.objects.create(
                    user=user,
                    attribute=data['attribute']
                )
            return user