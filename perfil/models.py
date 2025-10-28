from django.db import models
from django.contrib.auth import get_user_model

# Obtener el modelo de usuario activo de Django
User = get_user_model()

# NOTA: El modelo 'Perfil' ha sido eliminado de esta aplicación
# para evitar conflictos con los modelos EstudiantePerfil, ColaboradorPerfil,
# y PsicologoPerfil definidos en la aplicación 'users'.
# La lógica de perfil ahora se manejará directamente a través de esos modelos.
