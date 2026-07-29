from pathlib import Path
import os
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# SECRET_KEY / DEBUG come from environment in production. Locally, if you don't
# set them, these fall back to the old insecure dev defaults so nothing breaks.
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-ecommerce-secret-key-change-in-production')
DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# Set ALLOWED_HOSTS="yourapp.up.railway.app,yourdomain.com" as an env var in prod.
_allowed = os.environ.get('ALLOWED_HOSTS')
ALLOWED_HOSTS = _allowed.split(',') if _allowed else ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'store',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'store/templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'store.context_processors.cart_count',
                'store.context_processors.paypal_client_id',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# Uses Railway/Render's DATABASE_URL env var (Postgres) when present.
# Falls back to local sqlite.db for local dev with no setup needed.
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'store/static']
STATIC_ROOT = BASE_DIR / 'staticfiles'   # collectstatic writes here for whitenoise to serve
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'

# ── PayPal Sandbox ─────────────────────────────────────────────────────────────
# Set these as environment variables in production (Railway/Render dashboard).
# https://developer.paypal.com/dashboard/  →  My Apps & Credentials  →  Sandbox
# The hardcoded fallbacks below are the original sandbox demo keys — fine for
# local testing only, don't ship them as your real production credentials.
PAYPAL_CLIENT_ID     = os.environ.get('PAYPAL_CLIENT_ID', 'ASJ3Mv1nXQwUFf5RkfmZlGGl7EBUJ0jsLUamLRwJ-qpkmiQZolhitURiTr3ZsrC5JtbqUH7BJsrfiSgS')
PAYPAL_CLIENT_SECRET = os.environ.get('PAYPAL_CLIENT_SECRET', 'EHhZ_weLOE7m_vdaiwqP2zkTVM885QIHrGQ2_rXJYzCC2lWFo1F1wXC-YtQpOhp50WcUrqz3UwIPpHvD')
PAYPAL_MODE          = os.environ.get('PAYPAL_MODE', 'sandbox')   # 'live' in production
