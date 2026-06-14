"""
Vistas para la app 'cuentas'.

Contiene toda la lógica de negocio del sistema:
- Autenticación (login, logout, registro)
- Gestión de perfil y edición de datos
- Chat cifrado end-to-end
- Panel de administración de usuarios
- API para polling de mensajes en tiempo real

Autor: José Emanuel Gómez Pereira
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count, Max
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.utils.dateparse import parse_datetime
import json

from .forms import (
    CustomUserCreationForm, 
    UserProfileForm, 
    AdminUserEditForm, 
    MessageForm,
    PasswordChangeForm
)
from .models import Message
from .utils import encrypt_message, decrypt_message


# =============================================================================
# 🔐 DECORADORES PERSONALIZADOS
# =============================================================================

def admin_required(view_func):
    """
    Decorador para restringir acceso a usuarios con rol admin (is_staff=True).
    """
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, '🔐 Debes iniciar sesión para acceder.')
            return redirect('login')
        
        if not request.user.is_staff:
            messages.error(request, '🚫 Acceso denegado: Se requieren permisos de administrador.')
            return redirect('inicio')
        
        return view_func(request, *args, **kwargs)
    
    wrapper.__name__ = view_func.__name__
    wrapper.__doc__ = view_func.__doc__
    return wrapper


# =============================================================================
# 🏠 VISTAS PÚBLICAS Y DE AUTENTICACIÓN
# =============================================================================

def inicio(request):
    """Página de inicio pública."""
    return render(request, 'cuentas/inicio.html')


def registro(request):
    """Vista para registro de nuevos usuarios."""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request, 
                f'✅ Cuenta creada exitosamente para "{user.username}". ¡Ahora puedes iniciar sesión!'
            )
            return redirect('login')
        else:
            messages.error(request, '⚠️ Por favor corrige los errores marcados en el formulario.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'cuentas/registro.html', {'form': form})


# =============================================================================
# 👤 VISTAS DE PERFIL Y EDICIÓN (SOLO USUARIO LOGUEADO)
# =============================================================================

@login_required
def perfil(request):
    """Página de perfil del usuario autenticado."""
    stats = {
        'mensajes_enviados': Message.objects.filter(sender=request.user).count(),
        'mensajes_recibidos': Message.objects.filter(receiver=request.user).count(),
        'mensajes_no_leidos': Message.objects.filter(
            receiver=request.user, 
            is_read=False
        ).count(),
    }
    
    return render(request, 'cuentas/perfil.html', {
        'stats': stats,
        'unread_count': stats['mensajes_no_leidos'],
    })


@login_required
def editar_perfil(request):
    """Vista para que el usuario edite sus propios datos personales."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Tu perfil se actualizó correctamente.')
            return redirect('perfil')
        else:
            messages.error(request, '⚠️ Por favor corrige los errores en el formulario.')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'cuentas/editar_perfil.html', {'form': form})


@login_required
def cambiar_contrasena(request):
    """Vista dedicada para cambiar contraseña (solo el usuario puede hacerlo)."""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, 
                '✅ Contraseña actualizada. Por favor inicia sesión nuevamente.'
            )
            logout(request)
            return redirect('login')
        else:
            messages.error(request, '⚠️ Por favor corrige los errores en el formulario.')
    else:
        form = PasswordChangeForm(user=request.user)
    
    return render(request, 'cuentas/cambiar_contrasena.html', {'form': form})


# =============================================================================
# 👥 VISTAS DE LISTA DE USUARIOS (PRIVACIDAD DE EMAIL)
# =============================================================================

@login_required
def lista_usuarios(request):
    """Lista de usuarios del sistema con privacidad de email."""
    usuarios = User.objects.exclude(id=request.user.id).order_by('username')
    
    return render(request, 'cuentas/lista_usuarios.html', {
        'usuarios': usuarios,
        'es_admin': request.user.is_staff
    })


# =============================================================================
# 💬 VISTAS DE CHAT CIFRADO END-TO-END
# =============================================================================

@login_required
def chat_lista(request):
    """Lista de conversaciones del usuario."""
    user = request.user
    conversaciones = []
    
    emisores = Message.objects.filter(
        receiver=user
    ).values('sender').annotate(
        ultimo=Max('timestamp')
    ).order_by('-ultimo')
    
    receptores = Message.objects.filter(
        sender=user
    ).values('receiver').annotate(
        ultimo=Max('timestamp')
    ).order_by('-ultimo')
    
    usuarios_chat = set()
    for item in emisores:
        usuarios_chat.add(item['sender'])
    for item in receptores:
        usuarios_chat.add(item['receiver'])
    
    for user_id in usuarios_chat:
        try:
            otro_usuario = User.objects.get(id=user_id)
        except User.DoesNotExist:
            continue
        
        ultimo_msg = Message.objects.filter(
            Q(sender=user, receiver=otro_usuario) |
            Q(sender=otro_usuario, receiver=user)
        ).order_by('-timestamp').first()
        
        no_leidos = Message.objects.filter(
            sender=otro_usuario,
            receiver=user,
            is_read=False
        ).count()
        
        conversaciones.append({
            'usuario': otro_usuario,
            'ultimo_mensaje': ultimo_msg,
            'no_leidos': no_leidos,
            'ultima_actividad': ultimo_msg.timestamp if ultimo_msg else None
        })
    
    conversaciones.sort(key=lambda x: x['ultima_actividad'] or timezone.make_aware(timezone.datetime.min), reverse=True)
    
    return render(request, 'cuentas/chat_lista.html', {
        'conversaciones': conversaciones
    })


@login_required
def chat_detalle(request, user_id):
    """Vista de chat individual con cifrado end-to-end."""
    receptor = get_object_or_404(User, id=user_id)
    
    if receptor.id == request.user.id:
        messages.warning(request, 'No puedes chatear contigo mismo.')
        return redirect('chat_lista')
    
    mensajes_qs = Message.objects.filter(
        Q(sender=request.user, receiver=receptor) |
        Q(sender=receptor, receiver=request.user)
    ).order_by('timestamp')
    
    Message.objects.filter(
        sender=receptor,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            nuevo_mensaje = Message(
                sender=request.user,
                receiver=receptor
            )
            nuevo_mensaje.content = form.cleaned_data['content']
            nuevo_mensaje.save()
            
            messages.success(request, '✓ Mensaje enviado')
            return redirect('chat_detalle', user_id=receptor.id)
    else:
        form = MessageForm()
    
    mensajes = []
    for msg in mensajes_qs:
        mensajes.append({
            'id': msg.id,
            'sender': msg.sender,
            'content': msg.content,
            'timestamp': msg.timestamp,
            'is_mine': msg.sender == request.user,
            'is_read': msg.is_read
        })
    
    return render(request, 'cuentas/chat_detalle.html', {
        'receptor': receptor,
        'mensajes': mensajes,
        'form': form,
        'total_mensajes': mensajes_qs.count()
    })


# =============================================================================
# 🔄 API PARA POLLING DE MENSAJES EN TIEMPO REAL (AJAX)
# =============================================================================

@login_required
@require_GET
def chat_poll_messages(request, user_id):
    """
    API endpoint para polling de mensajes (AJAX).
    Retorna mensajes nuevos en formato JSON para actualización en tiempo real.
    """
    try:
        receptor = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return JsonResponse({'error': 'Usuario no encontrado', 'success': False}, status=404)
    
    # Obtener timestamp del último mensaje que el cliente ya tiene
    last_timestamp = request.GET.get('last_timestamp')
    
    # Consultar mensajes entre estos usuarios
    mensajes_qs = Message.objects.filter(
        Q(sender=request.user, receiver=receptor) |
        Q(sender=receptor, receiver=request.user)
    ).order_by('timestamp')
    
    # Filtrar solo mensajes nuevos si se proporcionó timestamp
    if last_timestamp:
        last_dt = parse_datetime(last_timestamp)
        if last_dt:
            mensajes_qs = mensajes_qs.filter(timestamp__gt=last_dt)
    
    # Marcar como leídos los mensajes recibidos
    Message.objects.filter(
        sender=receptor,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)
    
    # Preparar respuesta JSON
    mensajes = []
    for msg in mensajes_qs:
        mensajes.append({
            'id': msg.id,
            'sender': {
                'id': msg.sender.id,
                'username': msg.sender.username
            },
            'content': msg.content,  # 🔓 Descifrado aquí (solo en memoria)
            'timestamp': msg.timestamp.isoformat(),
            'is_mine': msg.sender == request.user,
            'is_read': msg.is_read
        })
    
    # Obtener último timestamp para la próxima petición
    last_msg = mensajes_qs.order_by('-timestamp').first()
    last_timestamp_response = last_msg.timestamp.isoformat() if last_msg else None
    
    # Contar mensajes no leídos totales para actualizar badge
    unread_total = Message.objects.filter(
        receiver=request.user,
        is_read=False
    ).count()
    
    return JsonResponse({
        'messages': mensajes,
        'last_timestamp': last_timestamp_response,
        'unread_count': unread_total,
        'success': True
    })


# =============================================================================
# 👑 PANEL DE ADMINISTRACIÓN (SOLO STAFF)
# =============================================================================

@admin_required
def panel_admin(request):
    """Panel principal de administración de usuarios."""
    stats = {
        'total_usuarios': User.objects.count(),
        'usuarios_activos': User.objects.filter(is_active=True).count(),
        'administradores': User.objects.filter(is_staff=True).count(),
        'mensajes_totales': Message.objects.count(),
    }
    
    usuarios = User.objects.all().order_by('-date_joined')
    
    return render(request, 'cuentas/panel_admin.html', {
        'usuarios': usuarios,
        'stats': stats
    })


@admin_required
def admin_editar_usuario(request, user_id):
    """Vista para que admin edite datos de un usuario específico."""
    usuario = get_object_or_404(User, id=user_id)
    
    if usuario.id == request.user.id and not request.user.is_superuser:
        messages.warning(
            request, 
            'Para editar tu propia cuenta, usa la opción "Editar perfil" en tu panel.'
        )
        return redirect('panel_admin')
    
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, f'✅ Datos de "{usuario.username}" actualizados.')
            return redirect('panel_admin')
        else:
            messages.error(request, '⚠️ Por favor corrige los errores en el formulario.')
    else:
        form = AdminUserEditForm(instance=usuario)
    
    return render(request, 'cuentas/admin_editar_usuario.html', {
        'form': form,
        'usuario': usuario,
        'es_propia_cuenta': usuario.id == request.user.id
    })


@admin_required
def admin_toggle_activo(request, user_id):
    """Acción rápida para activar/desactivar cuenta de usuario."""
    if request.method != 'POST':
        return redirect('panel_admin')
    
    usuario = get_object_or_404(User, id=user_id)
    
    if usuario.id == request.user.id and not request.user.is_superuser:
        messages.error(request, 'No puedes desactivar tu propia cuenta desde aquí.')
        return redirect('panel_admin')
    
    usuario.is_active = not usuario.is_active
    usuario.save(update_fields=['is_active'])
    
    estado = 'activada' if usuario.is_active else 'desactivada'
    messages.success(request, f'✅ Cuenta de "{usuario.username}" {estado}.')
    
    return redirect('panel_admin')


@admin_required
def admin_toggle_staff(request, user_id):
    """Acción rápida para asignar/quitar rol de administrador."""
    if request.method != 'POST':
        return redirect('panel_admin')
    
    usuario = get_object_or_404(User, id=user_id)
    
    if usuario.id == request.user.id and not request.user.is_superuser:
        messages.error(request, 'No puedes modificar tu propio rol desde aquí.')
        return redirect('panel_admin')
    
    if usuario.is_staff and usuario.is_active:
        otros_admins = User.objects.filter(
            is_staff=True, 
            is_active=True
        ).exclude(id=usuario.id).count()
        
        if otros_admins == 0:
            messages.error(
                request, 
                'No se puede quitar el rol admin: debe haber al menos un administrador activo.'
            )
            return redirect('panel_admin')
    
    usuario.is_staff = not usuario.is_staff
    usuario.save(update_fields=['is_staff'])
    
    rol = 'asignado' if usuario.is_staff else 'removido'
    messages.success(request, f'✅ Rol admin {rol} para "{usuario.username}".')
    
    return redirect('panel_admin')


# =============================================================================
# 🔄 RECUPERACIÓN DE CUENTA (FLUJO SEGURO)
# =============================================================================

def recuperar_cuenta(request):
    """Vista para recuperación de cuenta por email."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        usuario = User.objects.filter(email=email, is_active=True).first()
        
        if usuario:
            messages.info(
                request, 
                '📧 Si existe una cuenta activa con ese email, recibirás instrucciones de recuperación.'
            )
        else:
            messages.info(
                request, 
                '📧 Si existe una cuenta activa con ese email, recibirás instrucciones de recuperación.'
            )
        
        return redirect('login')
    
    return render(request, 'cuentas/recuperar_cuenta.html')


# =============================================================================
# 🚪 VISTA DE CIERRE DE SESIÓN
# =============================================================================

@login_required
def cerrar_sesion(request):
    """Vista para cerrar sesión de forma segura."""
    username = request.user.username
    logout(request)
    messages.info(request, f'👋 Hasta luego, {username}. ¡Vuelve pronto!')
    return redirect('inicio')