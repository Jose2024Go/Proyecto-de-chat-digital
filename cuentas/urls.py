"""
Configuración de URLs para la app 'cuentas'.

Define el mapeo entre rutas web y funciones vista, organizadas por:
1. Autenticación (login, logout, registro)
2. Perfil y edición de usuario
3. Chat cifrado + API polling en tiempo real
4. Panel de administración
5. Recuperación de cuenta

Autor: José Emanuel Gómez Pereira
"""

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

# =============================================================================
# PATRONES DE URL ORGANIZADOS POR MÓDULO
# =============================================================================

urlpatterns = [
    # -------------------------------------------------------------------------
    # 🏠 PÁGINAS PÚBLICAS Y AUTENTICACIÓN
    # -------------------------------------------------------------------------
    
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    
    path('login/', auth_views.LoginView.as_view(
        template_name='cuentas/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    
    path('logout/', auth_views.LogoutView.as_view(
        next_page='inicio'
    ), name='logout'),
    
    path('recuperar/', views.recuperar_cuenta, name='recuperar_cuenta'),
    
    # -------------------------------------------------------------------------
    # 👤 PERFIL Y EDICIÓN (SOLO USUARIO LOGUEADO)
    # -------------------------------------------------------------------------
    
    path('perfil/', views.perfil, name='perfil'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),
    path('perfil/cambiar-contrasena/', views.cambiar_contrasena, name='cambiar_contrasena'),
    path('perfil/cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    
    # -------------------------------------------------------------------------
    # 👥 LISTA DE USUARIOS (PRIVACIDAD DE EMAIL)
    # -------------------------------------------------------------------------
    
    path('usuarios/', views.lista_usuarios, name='lista_usuarios'),
    
    # -------------------------------------------------------------------------
    # 💬 CHAT CIFRADO END-TO-END (SOLO LOGUEADOS)
    # -------------------------------------------------------------------------
    
    path('chat/', views.chat_lista, name='chat_lista'),
    path('chat/<int:user_id>/', views.chat_detalle, name='chat_detalle'),
    
    # 🔥 API para polling de mensajes en tiempo real (AJAX)
    path('api/chat/<int:user_id>/poll/', views.chat_poll_messages, name='chat_poll_messages'),
    
    # -------------------------------------------------------------------------
    # 👑 PANEL DE ADMINISTRACIÓN (SOLO STAFF)
    # -------------------------------------------------------------------------
    
    path('admin-panel/', views.panel_admin, name='panel_admin'),
    path('admin-panel/usuario/<int:user_id>/editar/', views.admin_editar_usuario, name='admin_editar_usuario'),
    path('admin-panel/usuario/<int:user_id>/toggle-activo/', views.admin_toggle_activo, name='admin_toggle_activo'),
    path('admin-panel/usuario/<int:user_id>/toggle-staff/', views.admin_toggle_staff, name='admin_toggle_staff'),
]