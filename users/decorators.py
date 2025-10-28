from django.http import HttpResponseForbidden
from functools import wraps

def estudiante_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.es_estudiante():
            return HttpResponseForbidden("No tienes permisos para acceder a esta página")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def colaborador_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.es_colaborador():
            return HttpResponseForbidden("No tienes permisos para acceder a esta página")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def psicologo_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.es_psicologo():
            return HttpResponseForbidden("No tienes permisos para acceder a esta página")
        return view_func(request, *args, **kwargs)
    return _wrapped_view