from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import CupoCita, Psicologo
from .forms import CupoCitaForm, PsicologoForm
from users.decorators import psicologo_required, colaborador_required

def psicologia_inicio(request):
    cupos = CupoCita.objects.select_related('psicologo', 'psicologo__usuario').filter(reservado=False)
    contexto = {
        'cupos_citas': cupos
    }
    return render(request, 'psicologia/index.html', contexto)

@login_required
def crear_cita(request):
    # Verificar permisos: solo psicólogos y colaboradores
    if not (request.user.es_psicologo() or request.user.es_colaborador()):
        messages.error(request, "No tienes permisos para crear citas.")
        return redirect('psicologia:psicologia_inicio')

    if request.method == 'POST':
        form = CupoCitaForm(request.POST, request=request)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.creado_por = request.user
            cita.save()

            messages.success(request, f'Cita creada exitosamente para {cita.psicologo.nombre}')
            return redirect('psicologia:gestion_citas')
    else:
        form = CupoCitaForm(request=request)

    contexto = {
        'form': form,
        'es_psicologo': request.user.es_psicologo() if request.user.is_authenticated else False
    }
    return render(request, 'psicologia/crear_cita.html', contexto)

@login_required
def gestion_citas(request):
    # Solo psicólogos y colaboradores pueden gestionar citas
    if not (request.user.es_psicologo() or request.user.es_colaborador()):
        messages.error(request, "No tienes permisos para gestionar citas.")
        return redirect('psicologia:psicologia_inicio')

    if request.user.es_psicologo():
        # Psicólogos ven solo sus citas
        try:
            psicologo = Psicologo.objects.get(usuario=request.user)
            citas = CupoCita.objects.filter(psicologo=psicologo)
        except Psicologo.DoesNotExist:
            citas = CupoCita.objects.none()
    else:
        # Colaboradores ven todas las citas
        citas = CupoCita.objects.all()

    contexto = {
        'citas': citas.order_by('dia', 'horario')
    }
    return render(request, 'psicologia/gestion_citas.html', contexto)

@login_required
def reservar_cita(request, cita_id):
    if not request.user.es_estudiante():
        messages.error(request, "Solo los estudiantes pueden reservar citas.")
        return redirect('psicologia:psicologia_inicio')

    cita = get_object_or_404(CupoCita, id=cita_id)

    if cita.reservado:
        messages.error(request, "Esta cita ya está reservada.")
        return redirect('psicologia:psicologia_inicio')

    cita.reservado = True
    cita.estudiante = request.user
    cita.save()

    messages.success(request, f'Cita reservada exitosamente con {cita.psicologo.nombre}')
    
    return redirect('psicologia:mis_citas')

@login_required
def mis_citas(request):
    if request.user.es_estudiante():
        citas = CupoCita.objects.filter(estudiante=request.user, reservado=True)
    elif request.user.es_psicologo():
        try:
            psicologo = Psicologo.objects.get(usuario=request.user)
            citas = CupoCita.objects.filter(psicologo=psicologo, reservado=True)
        except Psicologo.DoesNotExist:
            citas = CupoCita.objects.none()
    else:
        citas = CupoCita.objects.none()

    contexto = {
        'citas': citas.order_by('dia', 'horario')
    }
    return render(request, 'psicologia/mis_citas.html', contexto)

@login_required
def cancelar_cita(request, cita_id):
    cita = get_object_or_404(CupoCita, id=cita_id)

    # Verificar permisos: estudiante dueño de la cita o psicólogo/colaborador
    puede_cancelar = (
            (request.user.es_estudiante() and cita.estudiante == request.user) or
            request.user.es_psicologo() or
            request.user.es_colaborador()
    )

    if not puede_cancelar:
        messages.error(request, "No tienes permisos para cancelar esta cita.")
        return redirect('psicologia:psicologia_inicio')

    cita.reservado = False
    cita.estudiante = None
    cita.save()

    messages.success(request, "Cita cancelada exitosamente.")
    return redirect('psicologia:mis_citas')