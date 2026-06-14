#!/usr/bin/env python
"""
crear_admin.py
Script para crear automáticamente un usuario administrador si no existe.
Ejecutar con: python crear_admin.py
"""
import os
import sys
import django

# Configurar Django para ejecutar fuera del servidor web
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


def crear_admin(username='admin', email='admin@ejemplo.com', password='@emix100pre'):
    """
    Crea un usuario administrador si no existe.
    
    Args:
        username: Nombre de usuario para el admin
        email: Email del admin (para recuperación)
        password: Contraseña (se encripta automáticamente)
        
    Returns:
        bool: True si se creó, False si ya existía
    """
    try:
        # Verificar si ya existe
        if User.objects.filter(username__iexact=username).exists():
            print(f"⚠️  El usuario '{username}' ya existe. No se realizó ninguna acción.")
            return False
        
        # Crear superusuario (is_staff=True, is_superuser=True)
        admin = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        
        print(f"✅ Admin creado exitosamente:")
        print(f"   • Usuario: @{admin.username}")
        print(f"   • Email: {admin.email}")
        print(f"   • Permisos: is_staff={admin.is_staff}, is_superuser={admin.is_superuser}")
        print(f"   • ID: {admin.id}")
        print(f"\n🔐 Recuerda cambiar la contraseña en producción.")
        return True
        
    except ValidationError as e:
        print(f"❌ Error de validación: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {type(e).__name__}: {e}")
        return False


if __name__ == '__main__':
    # Permitir argumentos personalizados: python crear_admin.py miadmin mi@email.com miPass123
    args = sys.argv[1:]
    username = args[0] if len(args) > 0 else 'admin'
    email = args[1] if len(args) > 1 else 'admin@ejemplo.com'
    password = args[2] if len(args) > 2 else '@emix100pre'
    
    exit(0 if crear_admin(username, email, password) else 1)