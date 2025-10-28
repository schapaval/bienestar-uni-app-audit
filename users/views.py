from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages
import traceback
from .forms import (
    StudentRegistrationForm,
    CollaboratorRegistrationForm,
    PsicologoRegistrationForm
)

class CustomLoginView(LoginView):
    template_name = 'users/login.html'

class StudentRegisterView(CreateView):
    model = Usuario
    form_class = StudentRegistrationForm
    template_name = 'users/register_student.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, 'Estudiante registrado exitosamente!')
            return response
        except Exception as e:
            messages.error(self.request, f'Error al registrar: {str(e)}')
            return self.form_invalid(form)

class CollaboratorRegisterView(CreateView):
    model = Usuario
    form_class = CollaboratorRegistrationForm
    template_name = 'users/register_collaborator.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, 'Colaborador registrado exitosamente!')
            return response
        except Exception as e:
            messages.error(self.request, f'Error al registrar: {str(e)}')
            return self.form_invalid(form)

class PsicologoRegisterView(CreateView):
    model = Usuario
    form_class = PsicologoRegistrationForm
    template_name = 'users/register_psicologo.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, 'Psicólogo registrado exitosamente!')
            return response
        except Exception as e:
            messages.error(self.request, f'Error al registrar: {str(e)}')
            return self.form_invalid(form)

def dashboard(request):
    """Vista de dashboard según el tipo de usuario"""
    if not request.user.is_authenticated:
        return redirect('login')

    context = {'user': request.user}

    if request.user.es_estudiante():
        template = 'users/dashboard_estudiante.html'
        context['perfil'] = getattr(request.user, 'estudianteperfil', None)
    elif request.user.es_colaborador():
        template = 'users/dashboard_colaborador.html'
        context['perfil'] = getattr(request.user, 'colaboradorperfil', None)
    elif request.user.es_psicologo():
        template = 'users/dashboard_psicologo.html'
        context['perfil'] = getattr(request.user, 'psicologoperfil', None)
    else:
        template = 'users/dashboard.html'

    return render(request, template, context)