import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv('OPENKLEST_DEBUG') == '1'
SECRET_KEY = os.environ.get('OPENKLEST_SECRET_KEY') or ('development-only' if DEBUG else '')
if not SECRET_KEY:
    raise RuntimeError('Set OPENKLEST_SECRET_KEY')
ALLOWED_HOSTS = os.getenv('OPENKLEST_HOSTS','labft.ru,www.labft.ru,localhost,127.0.0.1').split(',')
ROOT_URLCONF = 'webapp.urls'
INSTALLED_APPS = ['django.contrib.staticfiles','webapp']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.middleware.common.CommonMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'webapp/templates'],'APP_DIRS':True}]
DATABASES = {}
STATIC_URL = '/openklest-static/'
STATIC_ROOT = BASE_DIR/'public_static'
CATALOG_URL = '/openklest-catalog/'
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
