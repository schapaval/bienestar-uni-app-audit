from django.urls import path
from . import views

# Definición del namespace
app_name = 'logIn'

urlpatterns = [
    # Le añadimos un 'name' al path
    path('', views.logIn, name='login_base'),
    path('logout/', views.logOut, name='logout'),

]
