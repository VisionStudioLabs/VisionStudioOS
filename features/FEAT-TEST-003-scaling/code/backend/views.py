from django.http import JsonResponse
from django.views import View
from django.middleware.cors import CorsMiddleware
import json

class HealthCheckView(View):
    def get(self, request):
        return JsonResponse({'status': 'healthy'})

class DataView(View):
    def get(self, request):
        return JsonResponse({
            'message': 'Data endpoint',
            'feature': 'FEAT-TEST-003-scaling'
        })

# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('health', views.HealthCheckView.as_view(), name='health'),
    path('api/data', views.DataView.as_view(), name='data'),
]

# settings.py additions
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

CORS_ALLOW_ALL_ORIGINS = True
