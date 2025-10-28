# notificaciones/utils.py
from django.contrib.auth import get_user_model
from .models import Notificacion

User = get_user_model()

def crear_notificacion(usuario, titulo, mensaje, tipo='sistema', actividad_id=None, actividad_tipo=None):
    """
    Función utilitaria para crear notificaciones
    """
    notificacion = Notificacion.objects.create(
        usuario=usuario,
        titulo=titulo,
        mensaje=mensaje,
        tipo=tipo,
        actividad_id=actividad_id,
        actividad_tipo=actividad_tipo
    )
    return notificacion

# Funciones específicas para cada tipo de inscripción
def notificar_inscripcion_deporte(usuario, inscripcion):
    deporte = inscripcion.horario.deporte.nombre
    horario = f"{inscripcion.horario.dia} de {inscripcion.horario.horario}"
    lugar = inscripcion.horario.espacio
    profesor = inscripcion.horario.profesor
    
    crear_notificacion(
        usuario=usuario,
        titulo=f"✅ Inscripción confirmada - {deporte}",
        mensaje=f"**Actividad:** {deporte}\n**Fecha/Horario:** {horario}\n**Lugar:** {lugar}\n**Profesor:** {profesor}",
        tipo='deporte',
        actividad_id=inscripcion.id,
        actividad_tipo='deporte'
    )

def notificar_cita_psicologica(usuario, cita):
    psicologo = cita.psicologo.nombre
    fecha = cita.dia.strftime("%d/%m/%Y")
    horario = cita.horario
    
    crear_notificacion(
        usuario=usuario,
        titulo=f"🧠 Cita psicológica confirmada",
        mensaje=f"**Psicólogo:** {psicologo}\n**Fecha:** {fecha}\n**Horario:** {horario}",
        tipo='psicologia',
        actividad_id=cita.id,
        actividad_tipo='psicologia'
    )

def notificar_inscripcion_psu(usuario, inscripcion):
    actividad = inscripcion.actividad.nombre_actividad
    fecha = inscripcion.actividad.fecha.strftime("%d/%m/%Y")
    coordinador = inscripcion.actividad.nombre_coordinador
    
    crear_notificacion(
        usuario=usuario,
        titulo=f"🤝 Inscripción a proyecto social",
        mensaje=f"**Proyecto:** {actividad}\n**Fecha:** {fecha}\n**Coordinador:** {coordinador}",
        tipo='psu',
        actividad_id=inscripcion.id,
        actividad_tipo='psu'
    )

def notificar_inscripcion_cad(usuario, inscripcion):
    actividad = inscripcion.horario.actividad.nombre
    tipo_actividad = inscripcion.horario.actividad.get_tipo_display()
    horario = f"{inscripcion.horario.dia} de {inscripcion.horario.horario}"
    lugar = inscripcion.horario.espacio
    instructor = inscripcion.horario.profesor
    
    crear_notificacion(
        usuario=usuario,
        titulo=f"🎨 Inscripción confirmada - {actividad}",
        mensaje=f"**Actividad:** {actividad}\n**Tipo:** {tipo_actividad}\n**Horario:** {horario}\n**Lugar:** {lugar}\n**Instructor:** {instructor}",
        tipo='cad',
        actividad_id=inscripcion.id,
        actividad_tipo='cad'
    )