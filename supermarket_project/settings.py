"""
Django settings for supermarket_project project.

Configurado para despliegue en entornos locales, PythonAnywhere (U2) y Render (U4)
según las especificaciones del ciclo de vida y seguridad.
"""

import os
from pathlib import Path
import environ
from django.utils.csp import CSP

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Inicializar django-environ
env = environ.Env(
    DEBUG=(bool, False),
)

# Cargar variables de entorno desde .env si existe
env_file = os.path.join(BASE_DIR, '.env')
if os.path.exists(env_file):
    environ.Env.read_env(env_file)

# SECURITY WARNING: keep the secret key used in production secret!
# Sin valor por defecto: si falta en el entorno, Django no arranca (ImproperlyConfigured) en vez de usar una clave conocida.
SECRET_KEY = env('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env.bool('DEBUG', default=env.bool('DJANGO_DEBUG', default=False))

# Solo los dominios declarados en el entorno; sin comodines que acepten subdominios de otros usuarios.
ALLOWED_HOSTS = [h.strip() for h in env.list('ALLOWED_HOSTS', default=['127.0.0.1', 'localhost'])]

# Configuración de Seguridad y Proxy Reverso (Requerimientos PythonAnywhere - PDF)
CSRF_TRUSTED_ORIGINS = [o.strip() for o in env.list("CSRF_TRUSTED_ORIGINS", default=[])]

# En Render, el dominio público (*.onrender.com) lo define la plataforma en RENDER_EXTERNAL_HOSTNAME.
RENDER_EXTERNAL_HOSTNAME = env('RENDER_EXTERNAL_HOSTNAME', default='')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# Render (como antes PythonAnywhere) entrega HTTPS mediante su proxy inverso.
SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

# Cookies solo por HTTPS.
SECURE_SSL_REDIRECT = env.bool(
    "SECURE_SSL_REDIRECT",
    default=True,
)

SESSION_COOKIE_SECURE = env.bool(
    "SESSION_COOKIE_SECURE",
    default=True,
)

CSRF_COOKIE_SECURE = env.bool(
    "CSRF_COOKIE_SECURE",
    default=True,
)

# HSTS: inicialmente 1 hora para comprobar que todo funcione.
SECURE_HSTS_SECONDS = env.int(
    "SECURE_HSTS_SECONDS",
    default=3600,
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True)
# HSTS preload no aplica: el backend vive en un subdominio compartido (*.onrender.com),
# que no puede inscribirse en la lista de precarga de los navegadores.
SILENCED_SYSTEM_CHECKS = ["security.W021"]

INTERNAL_IPS = env.list(
    "INTERNAL_IPS",
    default=["127.0.0.1"],
)


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'tailwind',
    'theme',
    'crispy_forms',
    'crispy_tailwind',
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    'shopping.apps.ShoppingConfig',
]

CRISPY_ALLOWED_TEMPLATE_PACKS = "tailwind"
CRISPY_TEMPLATE_PACK = "tailwind"

TAILWIND_APP_NAME = 'theme'

default_npm = "/home/xavi/.local/share/mise/shims/npm"
NPM_BIN_PATH = env('NPM_BIN_PATH', default=default_npm if os.path.exists(default_npm) else None)


MIDDLEWARE = [
    # Primero, para que también las respuestas de preflight (OPTIONS) lleven o no las cabeceras CORS.
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    # Sirve los estáticos con DEBUG=False (contenedor Docker) sin depender de runserver.
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.csp.ContentSecurityPolicyMiddleware',
    'shopping.middleware.PrivateNoStoreMiddleware',
]

ROOT_URLCONF = 'supermarket_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'supermarket_project.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases
# Soporte para PyMySQL si se utiliza MySQL en PythonAnywhere
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except ImportError:
    pass

DATABASES = {
    'default': env.db_url(
        'DATABASE_URL',
        default=f"sqlite:///{os.path.join(BASE_DIR, 'db.sqlite3')}"
    )
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'es-es'

TIME_ZONE = 'America/Santiago'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images) y Media files (Especificación PDF)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "/static/"
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),
]

MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# Content Security Policy nativa de Django 6: la app solo usa recursos propios (CSS, JS e imágenes),
# sin código ni estilos en línea. Probada en todas las páginas del recorrido de ZAP.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF],
    "style-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "font-src": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
    "base-uri": [CSP.SELF],
    "object-src": [CSP.NONE],
}

# El JavaScript toma el token CSRF del formulario, no de la cookie: puede ser HttpOnly.
CSRF_COOKIE_HTTPONLY = True

# Los estáticos son públicos, pero no hace falta permitir que cualquier origen los lea por CORS.
WHITENOISE_ALLOW_ALL_ORIGINS = False

# API REST: solo JSON, autenticación por token y acceso solo con sesión de API válida.
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.TokenAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_PARSER_CLASSES': ['rest_framework.parsers.JSONParser'],
    'DEFAULT_THROTTLE_RATES': {'login': env('API_LOGIN_RATE', default='5/min')},
    'EXCEPTION_HANDLER': 'shopping.api.manejar_errores',
}

# CORS solo para la API y solo para los orígenes declarados en el entorno (en local, el cliente en :5500).
# Sin credenciales de navegador: el token viaja en la cabecera Authorization, no en cookies.
CORS_ALLOWED_ORIGINS = [o.strip() for o in env.list('CORS_ALLOWED_ORIGINS', default=[])]
CORS_URLS_REGEX = r'^/api/.*$'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication redirects
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'shopping:list_index'
LOGOUT_REDIRECT_URL = 'login'
