from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/student/', views.StudentRegisterView.as_view(), name='register_student'),
    path('register/collaborator/', views.CollaboratorRegisterView.as_view(), name='register_collaborator'),
    path('register/psicologo/', views.PsicologoRegisterView.as_view(), name='register_psicologo'),
    path('dashboard/', views.dashboard, name='dashboard'),
]