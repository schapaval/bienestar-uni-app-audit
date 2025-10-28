"""
URL configuration for BU project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.urls import include 


urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', include('logIn.urls')),
    path('mainMenu/', include('mainMenu.urls'), name='main_menu'),
    path('cadi/', include('cadi.urls')),
    path('deportes/', include('deportes.urls')),
    path('psicologia/', include('psicologia.urls')),
    path('torneoDeportivo/', include('torneoDeportivo.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('evaluacion/', include('evaluacion.urls')),
    path('perfil/', include('perfil.urls')),
    path('gestion/', include('gestion.urls')),
    path('busqueda/', include('busqueda.urls')),
    path('psu/', include('psu.urls', namespace='psu')),
    path('cad/', include('cad.urls')),
    path('calendario/', include('calendario.urls')),
    path('asistencia/', include('asistencia.urls')),
    path('notificaciones/', include('notificaciones.urls')),
    path('analitica/', include('analitica.urls')),

]
