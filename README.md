# 🔐 AuthChat Secure - Sistema de Autenticación con Chat Cifrado

Proyecto desarrollado con Django para la materia de Seguridad de Sistemas.

## 🚀 Instalación rápida
1. Clonar el repositorio
2. Crear entorno virtual: `python -m venv venv`
3. Activar: `venv\Scripts\activate` (Windows)
4. Instalar dependencias: `pip install -r requirements.txt`
5. Aplicar migraciones: `python manage.py migrate`
6. Ejecutar: `python manage.py runserver`

## 👤 Credenciales de prueba
- Usuario: `admin`
- Contraseña: `@emix100pre`

##  Seguridad
- Contraseñas hasheadas con PBKDF2
- Mensajes cifrados con Fernet (AES-128-CBC + HMAC)
- Control de acceso por roles (@admin_required)