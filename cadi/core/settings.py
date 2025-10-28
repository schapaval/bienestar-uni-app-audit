"""
Django settings for core project (desarrollo).

Generado por 'django-admin startproject' usando Django 5.2.6.
"""

from pathlib import Path

# --- Rutas base ---
BASE_DIR = Path(__file__).resolve().parent.parent

# --- Seguridad (OK para desarrollo) ---
SECRET_KEY = 'django-insecure-2f$!2_9$5=*r%zgd+q-6sxan%4e&4n_1u@4xd=3=8(gged0s00'
DEBUG = True
ALLOWED_HOSTS: list[str] = []

# --- Apps instaladas ---
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Nuestras apps
    'cadi',  # ← habilita la app del módulo CADI
]

# --- Middlewares (por defecto) ---
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

# --- Templates: usar carpeta backend/templates ---
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],   # ← importante
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',    # útil en desarrollo
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# --- Base de datos (sqlite para desarrollo) ---
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# --- Validaciones de contraseña (por defecto) ---
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --- Internacionalización ---
LANGUAGE_CODE = 'es'            # ← idioma español
TIME_ZONE = 'America/Bogota'    # ← zona horaria Colombia
USE_I18N = True
USE_TZ = True

# --- Archivos estáticos (CSS/JS/imagenes) ---
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # ← buscar en backend/static durante desarrollo

# --- Clave por defecto para PK ---
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'