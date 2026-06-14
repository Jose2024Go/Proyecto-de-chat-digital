"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/

Autor: José Emanuel Gómez Pereira
Proyecto: Sistema de Autenticación con Chat Cifrado
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Panel de administración nativo de Django
    path('admin/', admin.site.urls),
    
    # Incluir URLs de nuestra app 'cuentas'
    # Todas las rutas del sistema pasan por aquí
    path('', include('cuentas.urls')),
]

# Servir archivos media en desarrollo (imágenes subidas por usuarios)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)