"""
Django settings for config project.

Sistema de Autenticación con Chat Cifrado End-to-End
Proyecto desarrollado para: Seguridad de Sistemas - 7mo Semestre
Autor: José Emanuel Gómez Pereira
"""

import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured  # ✅ IMPORTANTE: Agregar esta línea

# =============================================================================
# 📁 CONFIGURACIÓN DE RUTAS Y DIRECTORIOS
# =============================================================================

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# =============================================================================
# 🔐 CONFIGURACIÓN DE SEGURIDAD CRÍTICA
# =============================================================================

# SECURITY WARNING: keep the secret key used in production secret!
# En producción, usa una variable de entorno: export DJANGO_SECRET_KEY="tu-clave-segura"
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-us0ydj-lpg&%#=iua++53xy2&wi#@b2nxcafwmugwwq8x!a$w%'
)

# SECURITY WARNING: don't run with debug turned on in production!
# Cambiar a False en producción y configurar ALLOWED_HOSTS
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# Hosts permitidos para servir la aplicación
# En producción: ALLOWED_HOSTS = ['tudominio.com', 'www.tudominio.com', 'IP_DEL_SERVIDOR']
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')


# =============================================================================
# 🔐 CONFIGURACIÓN DE CIFRADO PARA CHAT (CORREGIDO)
# =============================================================================

from cryptography.fernet import Fernet

# Clave para cifrar mensajes del chat usando Fernet (AES-128-CBC con HMAC)
# Requisitos: 32 bytes codificados en URL-safe base64
# 
# 🔧 PARA GENERAR UNA CLAVE NUEVA (ejecutar en terminal):
# python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
#
# ⚠️ EN PRODUCCIÓN: Usar variable de entorno, NUNCA hardcodear:
# export CHAT_ENCRYPTION_KEY="gAAAAABl..."

def _get_encryption_key():
    """Obtiene la clave de cifrado desde entorno o usa valor de desarrollo"""
    key = os.environ.get('CHAT_ENCRYPTION_KEY')
    if key:
        return key.encode() if isinstance(key, str) else key
    # Valor por defecto SOLO para desarrollo (debe ser clave Fernet válida)
    # Generar una clave real para desarrollo:
    # python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    return Fernet.generate_key()  # ✅ Mejor: generar clave válida automáticamente

CHAT_ENCRYPTION_KEY = _get_encryption_key()

# Validar que la clave tenga el formato correcto para Fernet
try:
    _test_cipher = Fernet(CHAT_ENCRYPTION_KEY)
except Exception as e:
    raise ImproperlyConfigured(  # ✅ Ahora sí está importado
        f"CHAT_ENCRYPTION_KEY inválida. Debe ser una clave Fernet de 32 bytes en base64 URL-safe. Error: {e}"
    )


# =============================================================================
# 🛡️ CONFIGURACIÓN DE SEGURIDAD ADICIONAL (OWASP Recommendations)
# =============================================================================

# Protección contra ataques XSS en navegadores antiguos
SECURE_BROWSER_XSS_FILTER = True

# Prevenir que el sitio sea cargado en iframes (protección clickjacking)
X_FRAME_OPTIONS = 'DENY'

# Prevenir MIME type sniffing
SECURE_CONTENT_TYPE_NOSNIFF = True

# Cookies CSRF solo accesibles vía HTTP (no JavaScript)
CSRF_COOKIE_HTTPONLY = True

# Cookies de sesión solo accesibles vía HTTP (no JavaScript)
SESSION_COOKIE_HTTPONLY = True

# Cookies seguras (solo HTTPS) - activar en producción con HTTPS
# CSRF_COOKIE_SECURE = True
# SESSION_COOKIE_SECURE = True

# Redirección automática a HTTPS en producción
# SECURE_SSL_REDIRECT = True

# HSTS (HTTP Strict Transport Security) para producción
# SECURE_HSTS_SECONDS = 3600
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True

# Política de referer para proteger información sensible
SECURE_REFERRER_POLICY = 'same-origin'


# =============================================================================
# 📧 CONFIGURACIÓN DE EMAIL PARA RECUPERACIÓN DE CUENTA
# =============================================================================

# Backend de email para DESARROLLO: muestra emails en la terminal (no los envía)
# Ideal para pruebas sin configurar SMTP real
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# =============================================================================
# CONFIGURACIÓN DE EMAIL PARA PRODUCCIÓN (descomentar y configurar)
# =============================================================================
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
# EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
# EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'
# EMAIL_USE_SSL = os.environ.get('EMAIL_USE_SSL', 'False') == 'True'
# EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
# EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
# DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER)
# SERVER_EMAIL = DEFAULT_FROM_EMAIL
# EMAIL_TIMEOUT = 30  # Timeout en segundos para conexiones SMTP


# =============================================================================
# 🔁 CONFIGURACIÓN DE AUTENTICACIÓN Y REDIRECCIONES
# =============================================================================

# URL para redirigir usuarios no autenticados que intentan acceder a vistas protegidas
LOGIN_URL = 'login'

# URL para redirigir después de iniciar sesión exitosamente
LOGIN_REDIRECT_URL = '/perfil/'

# URL para redirigir después de cerrar sesión
LOGOUT_REDIRECT_URL = '/'

# Nombre del campo usado para autenticación (por defecto: username)
# AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']

# Tiempo de vida de la sesión (2 semanas por defecto)
# SESSION_COOKIE_AGE = 1209600  # 14 días en segundos

# Expirar sesión al cerrar el navegador
# SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# Guardar sesión en cada request para actualizar último acceso
# SESSION_SAVE_EVERY_REQUEST = False


# =============================================================================
# 🌐 CONFIGURACIÓN DE IDIOMA Y ZONA HORARIA
# =============================================================================

# Código de idioma para la interfaz (español)
LANGUAGE_CODE = 'es'

# Zona horaria del servidor
# Opciones comunes: 'UTC', 'America/La_Paz', 'America/Mexico_City', 'America/Bogota'
TIME_ZONE = 'UTC'

# Habilitar internacionalización (traducciones)
USE_I18N = True

# Habilitar soporte de zonas horarias en datetimes
USE_TZ = True

# Formatos de fecha y hora para español
DATE_FORMAT = 'd/m/Y'
DATETIME_FORMAT = 'd/m/Y H:i'
TIME_FORMAT = 'H:i'
SHORT_DATE_FORMAT = 'd/m/Y'
SHORT_DATETIME_FORMAT = 'd/m/Y H:i'

# Separadores para números en español
DECIMAL_SEPARATOR = ','
THOUSAND_SEPARATOR = '.'
NUMBER_GROUPING = 3


# =============================================================================
# 🗄️ CONFIGURACIÓN DE BASE DE DATOS
# =============================================================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        # Opciones adicionales para SQLite
        'OPTIONS': {
            'timeout': 20,  # Timeout para transacciones bloqueadas
        }
    }
}

# =============================================================================
# CONFIGURACIÓN PARA PRODUCCIÓN CON POSTGRESQL (ejemplo - descomentar si usas)
# =============================================================================
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': os.environ.get('DB_NAME', 'mi_proyecto_auth'),
#         'USER': os.environ.get('DB_USER', 'postgres'),
#         'PASSWORD': os.environ.get('DB_PASSWORD', ''),
#         'HOST': os.environ.get('DB_HOST', 'localhost'),
#         'PORT': os.environ.get('DB_PORT', '5432'),
#         'CONN_MAX_AGE': 600,  # Reutilizar conexiones por 10 minutos
#         'OPTIONS': {
#             'sslmode': 'require',  # Requiere conexión SSL en producción
#         }
#     }
# }

# Configuración para MySQL (alternativa)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': os.environ.get('DB_NAME', 'mi_proyecto_auth'),
#         'USER': os.environ.get('DB_USER', 'root'),
#         'PASSWORD': os.environ.get('DB_PASSWORD', ''),
#         'HOST': os.environ.get('DB_HOST', 'localhost'),
#         'PORT': os.environ.get('DB_PORT', '3306'),
#         'OPTIONS': {
#             'charset': 'utf8mb4',
#             'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
#         }
#     }
# }


# =============================================================================
# 🔐 VALIDACIÓN DE CONTRASEÑAS (Políticas de seguridad)
# =============================================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        'OPTIONS': {
            'user_attributes': ('username', 'email', 'first_name', 'last_name'),
            'max_similarity': 0.7,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,  # Mínimo 8 caracteres
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# =============================================================================
# 🧩 CONFIGURACIÓN DE MIDDLEWARE (Orden importante - no modificar)
# =============================================================================

MIDDLEWARE = [
    # Seguridad: Cabeceras HTTP de seguridad
    'django.middleware.security.SecurityMiddleware',
    
    # Sesiones: Manejo de sesiones de usuario
    'django.contrib.sessions.middleware.SessionMiddleware',
    
    # Internacionalización: Soporte para múltiples idiomas
    'django.middleware.locale.LocaleMiddleware',
    
    # Peticiones comunes: Manejo de CORS, compresión, etc.
    'django.middleware.common.CommonMiddleware',
    
    # CSRF: Protección contra falsificación de peticiones cruzadas
    'django.middleware.csrf.CsrfViewMiddleware',
    
    # Autenticación: Manejo de usuarios logueados
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    
    # Mensajes: Sistema de notificaciones flash (éxito, error, info)
    'django.contrib.messages.middleware.MessageMiddleware',
    
    # Clickjacking: Protección contra inserción en iframes maliciosos
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# =============================================================================
# 🔗 CONFIGURACIÓN DE URLS Y APLICACIÓN WSGI/ASGI
# =============================================================================

# Módulo principal de configuración de URLs del proyecto
ROOT_URLCONF = 'config.urls'

# Configuración de plantillas Django
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Carpeta global de templates (opcional)
        'APP_DIRS': True,  # Buscar templates dentro de cada app registrada
        'OPTIONS': {
            'context_processors': [
                # Request: Permite acceder a request en templates
                'django.template.context_processors.request',
                
                # Auth: Permite usar {{ user }} en templates
                'django.contrib.auth.context_processors.auth',
                
                # Messages: Permite mostrar mensajes flash en templates
                'django.contrib.messages.context_processors.messages',
                
                # Debug: Solo disponible si DEBUG=True (para desarrollo)
                'django.template.context_processors.debug',
                
                # Static: Permite usar {% static 'ruta/archivo' %}
                'django.template.context_processors.static',
            ],
            # Opciones adicionales para producción
            'string_if_invalid': '' if DEBUG else '[[ERROR: Variable no encontrada: %s]]',
            'debug': DEBUG,
        },
    },
]

# Aplicación WSGI para servidores de producción (Gunicorn, uWSGI, etc.)
WSGI_APPLICATION = 'config.wsgi.application'

# Aplicación ASGI para servidores asíncronos (Daphne, Uvicorn - opcional)
# ASGI_APPLICATION = 'config.asgi.application'


# =============================================================================
# 🗄️ CONFIGURACIÓN DE ARCHIVOS ESTÁTICOS Y MEDIA
# =============================================================================

# URL base para servir archivos estáticos (CSS, JS, imágenes)
STATIC_URL = '/static/'

# Directorios adicionales para buscar archivos estáticos (fuera de las apps)
STATICFILES_DIRS = [
    BASE_DIR / 'static',  # Carpeta 'static/' en la raíz del proyecto
]

# Directorio donde se recolectarán los estáticos para producción
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Buscadores de archivos estáticos (no modificar normalmente)
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]

# Configuración para archivos subidos por usuarios (imágenes, documentos)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Límites para subida de archivos (seguridad)
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5 MB máximo por archivo
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5 MB máximo en datos POST


# =============================================================================
# 🧩 APLICACIONES INSTALADAS (INSTALLED_APPS)
# =============================================================================

INSTALLED_APPS = [
    # === Aplicaciones de Django (contrib) ===
    'django.contrib.admin',        # Panel de administración nativo
    'django.contrib.auth',         # Sistema de autenticación y usuarios
    'django.contrib.contenttypes', # Sistema de tipos de contenido (para relaciones genéricas)
    'django.contrib.sessions',     # Manejo de sesiones basadas en base de datos
    'django.contrib.messages',     # Sistema de mensajería flash (éxito, error, info)
    'django.contrib.staticfiles',  # Gestión de archivos estáticos
    
    # === Aplicaciones del proyecto ===
    'cuentas',  # 🔥 Nuestra app principal: autenticación + chat cifrado
]


# =============================================================================
# ⚙️ CONFIGURACIONES ADICIONALES DEL PROYECTO
# =============================================================================

# Campo por defecto para claves primarias autoincrementales
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Configuración del sistema de mensajería (messages framework)
MESSAGE_STORAGE = 'django.contrib.messages.storage.fallback.FallbackStorage'

# Configuración de caché (por defecto: memoria local para desarrollo)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Configuración para producción con Redis (descomentar si usas)
# CACHES = {
#     'default': {
#         'BACKEND': 'django_redis.cache.RedisCache',
#         'LOCATION': os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/1'),
#         'OPTIONS': {
#             'CLIENT_CLASS': 'django_redis.client.DefaultClient',
#             'PASSWORD': os.environ.get('REDIS_PASSWORD', ''),
#         }
#     }
# }

# Configuración de logging para desarrollo (personalizable)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO' if DEBUG else 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'cuentas': {
            'handlers': ['console'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
    },
}


# =============================================================================
# 🔐 CONFIGURACIONES ESPECÍFICAS PARA EL CHAT CIFRADO
# =============================================================================

# Límite de caracteres por mensaje de chat (validación en backend)
CHAT_MESSAGE_MAX_LENGTH = 1000

# Tiempo en segundos para marcar mensajes como "en línea" (para futura funcionalidad)
CHAT_ONLINE_TIMEOUT = 300  # 5 minutos

# Número máximo de mensajes a cargar por página en el chat (para paginación futura)
CHAT_MESSAGES_PER_PAGE = 50

# Permitir edición de mensajes enviados (False = solo lectura después de enviar)
CHAT_ALLOW_MESSAGE_EDIT = False

# Tiempo máximo para editar un mensaje después de enviarlo (en segundos)
CHAT_EDIT_TIME_LIMIT = 300  # 5 minutos


# =============================================================================
# 🚀 CONFIGURACIONES PARA PRODUCCIÓN (descomentar cuando despliegues)
# =============================================================================

# if not DEBUG:
#     # Forzar HTTPS en todas las peticiones
#     SECURE_SSL_REDIRECT = True
#     
#     # Cookies solo vía HTTPS
#     SESSION_COOKIE_SECURE = True
#     CSRF_COOKIE_SECURE = True
#     
#     # HSTS: Forzar HTTPS por 1 año (31536000 segundos)
#     SECURE_HSTS_SECONDS = 31536000
#     SECURE_HSTS_INCLUDE_SUBDOMAINS = True
#     SECURE_HSTS_PRELOAD = True
#     
#     # Prevenir MIME sniffing
#     SECURE_CONTENT_TYPE_NOSNIFF = True
#     
#     # Proteger contra clickjacking
#     X_FRAME_OPTIONS = 'DENY'
#     
#     # Referrer policy para proteger datos sensibles
#     SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
#     
#     # Desactivar caché para páginas sensibles
#     SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


# =============================================================================
# 📋 VARIABLES DE ENTORNO REQUERIDAS PARA PRODUCCIÓN
# =============================================================================
"""
Para desplegar en producción, configura estas variables de entorno:

# Seguridad
export DJANGO_SECRET_KEY="tu-clave-secreta-generada-con-django-get-secret-key"
export DJANGO_DEBUG="False"
export DJANGO_ALLOWED_HOSTS="tudominio.com,www.tudominio.com,IP_DEL_SERVIDOR"

# Cifrado de chat
export CHAT_ENCRYPTION_KEY="gAAAAABl... (clave generada con Fernet.generate_key())"

# Base de datos (si usas PostgreSQL)
export DB_NAME="mi_proyecto_auth"
export DB_USER="postgres"
export DB_PASSWORD="tu-contraseña-segura"
export DB_HOST="localhost"
export DB_PORT="5432"

# Email (para recuperación de cuenta)
export EMAIL_HOST="smtp.gmail.com"
export EMAIL_PORT="587"
export EMAIL_USE_TLS="True"
export EMAIL_HOST_USER="tu_email@gmail.com"
export EMAIL_HOST_PASSWORD="tu_app_password_de_gmail"
export DEFAULT_FROM_EMAIL="tu_email@gmail.com"

# Redis (opcional, para caché en producción)
export REDIS_URL="redis://127.0.0.1:6379/1"
export REDIS_PASSWORD="tu-contraseña-redis"
"""