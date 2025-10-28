# deportes/admin.py

from django.contrib import admin
from .models import Deporte, HorarioDeporte # 1. Importa tus modelos

# 2. Registra los modelos en el sitio de administración
# Si Deporte ya estaba registrado en un archivo anterior, asegúrate de que no haya otra llamada a register(Deporte)
admin.site.register(Deporte)
admin.site.register(HorarioDeporte)
