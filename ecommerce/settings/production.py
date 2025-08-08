from .base import *

import environ
import os

env = environ.Env()

environ.Env.read_env(os.path.join(BASE_DIR / ".env"))

STATIC_ROOT = "staticfiles"

DEBUG = False

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': env('DB_NAME'),
        'USER': env('DB_USER'),
        'PASSWORD': env('DB_PASSWORD'),
        'HOST': env('DB_HOST'),
        'PORT': env('DB_PORT'),
    }
}

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = env('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD')  # Use App Password if using Gmail
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL')

STATIC_ROOT = BASE_DIR / 'staticfiles'  # <-- Add this
