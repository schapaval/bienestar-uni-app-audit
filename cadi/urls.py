from django.urls import path
from . import views

app_name = "cadi"

urlpatterns = [
    path("", views.actividad_list, name="list"),
    path("publicar/", views.actividad_create, name="create"),
]
