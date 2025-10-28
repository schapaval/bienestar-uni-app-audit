from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, EstudiantePerfil, ColaboradorPerfil, PsicologoPerfil

# Formulario personalizado para crear usuarios en el admin
class UsuarioCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    # Campos adicionales para estudiantes
    career = forms.CharField(max_length=100, required=False, label="Carrera")
    semester = forms.IntegerField(required=False, label="Semestre")
    
    class Meta:
        model = Usuario
        fields = ('username', 'email', 'tipo_usuario', 'password1', 'password2', 'career', 'semester')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mostrar campos de carrera y semestre solo si es estudiante
        self.fields['career'].required = False
        self.fields['semester'].required = False
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.tipo_usuario = self.cleaned_data['tipo_usuario']
        
        if commit:
            user.save()
            # Crear perfil según el tipo de usuario con valores por defecto
            if user.tipo_usuario == 'estudiante':
                EstudiantePerfil.objects.create(
                    user=user,
                    career=self.cleaned_data.get('career', 'Por definir'),
                    semester=self.cleaned_data.get('semester', 1)
                )
            elif user.tipo_usuario == 'colaborador':
                ColaboradorPerfil.objects.create(
                    user=user,
                    attribute=self.cleaned_data.get('attribute', 'Por definir')
                )
            elif user.tipo_usuario == 'psicologo':
                PsicologoPerfil.objects.create(
                    user=user,
                    attribute=self.cleaned_data.get('attribute', 'Por definir')
                )
        return user

# Inlines para los perfiles específicos
class EstudiantePerfilInline(admin.StackedInline):
    model = EstudiantePerfil
    extra = 0
    can_delete = False
    fields = ('career', 'semester', 'deportes')

class ColaboradorPerfilInline(admin.StackedInline):
    model = ColaboradorPerfil
    extra = 0
    can_delete = False
    fields = ('attribute',)

class PsicologoPerfilInline(admin.StackedInline):
    model = PsicologoPerfil
    extra = 0
    can_delete = False
    fields = ('attribute',)

@admin.register(Usuario)
class CustomUserAdmin(UserAdmin):
    add_form = UsuarioCreationForm
    
    # Campos para crear nuevo usuario
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'tipo_usuario', 'password1', 'password2'),
        }),
        ('Información de Estudiante (opcional)', {
            'classes': ('collapse',),
            'fields': ('career', 'semester'),
            'description': 'Complete estos campos solo si está registrando un estudiante'
        }),
    )
    
    # Campos para editar usuario existente
    fieldsets = UserAdmin.fieldsets + (
        ('Tipo de usuario', {'fields': ('tipo_usuario',)}),
    )

    list_display = ('username', 'email', 'tipo_usuario', 'is_staff')
    list_filter = ('tipo_usuario', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email')

    def get_inlines(self, request, obj=None):
        if obj is None:
            return []
        if obj.tipo_usuario == 'estudiante':
            return [EstudiantePerfilInline]
        if obj.tipo_usuario == 'colaborador':
            return [ColaboradorPerfilInline]
        if obj.tipo_usuario == 'psicologo':
            return [PsicologoPerfilInline]
        return []

    def save_model(self, request, obj, form, change):
        """Guardar el modelo y crear perfil si es necesario"""
        # Primero guardar el usuario
        super().save_model(request, obj, form, change)
        
        # Solo crear perfil si es un nuevo usuario y no existe
        if not change:
            if obj.tipo_usuario == 'estudiante' and not hasattr(obj, 'estudianteperfil'):
                EstudiantePerfil.objects.create(
                    user=obj,
                    career='Por definir',  # Valor por defecto
                    semester=1  # Valor por defecto
                )
            elif obj.tipo_usuario == 'colaborador' and not hasattr(obj, 'colaboradorperfil'):
                ColaboradorPerfil.objects.create(
                    user=obj,
                    attribute='Por definir'
                )
            elif obj.tipo_usuario == 'psicologo' and not hasattr(obj, 'psicologoperfil'):
                PsicologoPerfil.objects.create(
                    user=obj,
                    attribute='Por definir'
                )

    def get_form(self, request, obj=None, **kwargs):
        """Personalizar el formulario según el contexto"""
        defaults = {}
        if obj is None:
            defaults['form'] = self.add_form
        defaults.update(kwargs)
        return super().get_form(request, obj, **defaults)

# Admin para los perfiles por separado
@admin.register(EstudiantePerfil)
class EstudiantePerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'career', 'semester')
    list_filter = ('career', 'semester')
    search_fields = ('user__username', 'user__email', 'career')
    raw_id_fields = ('user',)

@admin.register(ColaboradorPerfil)
class ColaboradorPerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'attribute')
    search_fields = ('user__username', 'user__email', 'attribute')
    raw_id_fields = ('user',)

@admin.register(PsicologoPerfil)
class PsicologoPerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'attribute')
    search_fields = ('user__username', 'user__email', 'attribute')
    raw_id_fields = ('user',)