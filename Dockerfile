# Imagen base con Python
FROM python:3.12

# Directorio de trabajo
WORKDIR /app

# Copiar dependencias
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copiar el resto del proyecto
COPY . /app/

# Exponer el puerto
EXPOSE 8000

# Comando por defecto
CMD ["bash", "-c", "python manage.py runserver 0.0.0.0:${PORT:-8000}"]
