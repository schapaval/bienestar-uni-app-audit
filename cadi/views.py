from datetime import datetime
from django.shortcuts import render, redirect
from django.http import HttpResponseBadRequest
from .models import Actividad

def actividad_list(request):
    actividades = Actividad.objects.filter(publicada=True).order_by("inicio")
    return render(request, "cadi/actividad_list.html", {"actividades": actividades})

def actividad_create(request):
    if request.method == "POST":
        data = request.POST
        req = [data.get(k, "").strip() for k in ("titulo","descripcion","categoria","lugar","fecha","hora")]
        if not all(req):
            return HttpResponseBadRequest("Faltan campos requeridos.")
        try:
            inicio = datetime.strptime(f"{data['fecha']} {data['hora']}", "%Y-%m-%d %H:%M")
        except ValueError:
            return HttpResponseBadRequest("Fecha u hora inválida.")
        Actividad.objects.create(
            titulo=data["titulo"].strip(),
            descripcion=data["descripcion"].strip(),
            categoria=data["categoria"],
            lugar=data["lugar"].strip(),
            inicio=inicio,
            publicada=(data.get("publicada","si") == "si"),
        )
        return redirect("cadi:list")
    return render(request, "cadi/actividad_form.html")
