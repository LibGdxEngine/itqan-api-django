from .base import *
import os

# Security Settings
DEBUG = False
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# Static Files Configuration
STATIC_URL = '/static/'
STATIC_ROOT = '/app/staticfiles'

# Disable Django's static file serving in production (nginx handles it)
STATICFILES_DIRS = []

# Ensure proper static file handling
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True

# CSRF Settings for production with nginx proxy
CSRF_TRUSTED_ORIGINS = [
    "https://xn--kgbei0hva.com",
    "https://www.xn--kgbei0hva.com",
    "https://إتقان.com",
    "https://www.إتقان.com",
]


# CORS Settings
CORS_ALLOW_ALL_ORIGINS = False

CORS_ALLOWED_ORIGINS = [
    h.strip() for h in env("CORS_ALLOWED_ORIGINS", default="").split(",") if h.strip()
] if env("CORS_ALLOWED_ORIGINS", default="") else [
    "http://72.60.17.213:3000",       # frontend running on VPS
    "http://xn--kgbei0hva.com",      # Arabic domain
    "https://xn--kgbei0hva.com",     # HTTPS (for when SSL is added)
    "http://إتقان.com",              # Arabic domain in unicode (optional)
    "https://إتقان.com",
]

CORS_ALLOW_CREDENTIALS = True

# Database Connection Pooling
DATABASES['default'].update({
    'CONN_MAX_AGE': 60,
})

# Cache Configuration (Using database cache for production without Redis)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}

# Session Configuration (Using database sessions)
SESSION_ENGINE = 'django.contrib.sessions.backends.db'

# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/app/logs/django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')

# Static Files Configuration for Production
# Disable WhiteNoise since nginx is serving static files directly
# STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Ensure static files are collected to the correct location
STATICFILES_DIRS = []
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]

# Media Files Configuration for Large Video Uploads
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024 * 1024  # 2GB - Allow large video files
DATA_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024 * 1024  # 2GB - Allow large video files
FILE_UPLOAD_PERMISSIONS = 0o644

# Media Files Settings
MEDIA_URL = '/media/'  # Must be relative path, not absolute URL
MEDIA_ROOT = '/app/media'

# Large file upload settings
# FILE_UPLOAD_TEMP_DIR = '/tmp/django_uploads'  # Comment out to use default temp directory
DATA_UPLOAD_MAX_NUMBER_FIELDS = 1000  # Increase for complex forms
