from django.urls import path
from . import views

urlpatterns = [
    # por ejemplo:
    path('', views.mi_vista, name='mi_vista'),
]
