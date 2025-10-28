from django.urls import path    
from . import views

urlpatterns = [
    
    path('', views.main_menu_view, name='main_menu'),
    
]