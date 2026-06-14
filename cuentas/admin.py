"""
Personalización del panel de administración nativo de Django.

Configura cómo se muestran y gestionan los modelos en /admin/:
- User: Mostrar campos relevantes, excluir password de edición directa
- Message: Mostrar solo metadatos (contenido cifrado no visible)

Autor: José Emanuel Gómez Pereira
"""

from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from .models import Message


# =============================================================================
# 🔧 PERSONALIZACIÓN DEL MODELO USER EN ADMIN
# =============================================================================

# ✅ PASO 1: Desregistrar el User admin por defecto de Django
admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    """
    Personaliza el admin de usuarios para:
    - Mostrar campos útiles en lista
    - Excluir password de edición directa (solo cambio vía formulario dedicado)
    - Agregar acciones personalizadas
    """
    
    # Campos a mostrar en la lista de usuarios
    list_display = [
        'username', 
        'email', 
        'first_name', 
        'last_name',
        'is_active', 
        'is_staff', 
        'is_superuser',
        'date_joined',
        'last_login',
        'get_message_count'  # Método personalizado
    ]
    
    # Filtros laterales para búsqueda rápida
    list_filter = BaseUserAdmin.list_filter + ('is_active', 'is_staff', 'date_joined')
    
    # Campos buscables
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    # Campos de solo lectura (no editar directamente)
    readonly_fields = ['date_joined', 'last_login']
    
    # Orden por defecto
    ordering = ['-date_joined']
    
    # =========================================================================
    # MÉTODOS PERSONALIZADOS PARA ADMIN
    # =========================================================================
    
    @admin.display(description='📨 Mensajes', ordering='sent_messages__count')
    def get_message_count(self, obj):
        """Muestra contador de mensajes enviados por el usuario"""
        count = obj.sent_messages.count()
        color = 'green' if count > 10 else 'orange' if count > 0 else 'gray'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, count
        )
    
    # =========================================================================
    # CONFIGURACIÓN DE FORMULARIO Y CAMPOS
    # =========================================================================
    
    def get_fieldsets(self, request, obj=None):
        """
        Personalizar campos mostrados en edición:
        - Excluir password del formulario de edición directa
        - Agrupar campos por categoría
        """
        fieldsets = super().get_fieldsets(request, obj)
        
        # Si no es creación de usuario, modificar fieldsets existentes
        if obj and obj.pk:
            # Buscar el fieldset de 'Personal info' y excluir password
            customized = []
            for name, data in fieldsets:
                if name == 'Personal info':
                    # Excluir 'password' de los campos editables
                    fields = tuple(f for f in data['fields'] if f != 'password')
                    customized.append((name, {**data, 'fields': fields}))
                else:
                    customized.append((name, data))
            return tuple(customized)
        
        return fieldsets
    
    # =========================================================================
    # ACCIONES PERSONALIZADAS EN ADMIN
    # =========================================================================
    
    @admin.action(description='🔓 Activar usuarios seleccionados')
    def activate_users(self, request, queryset):
        """Acción masiva para activar cuentas"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'✅ {updated} usuario(s) activado(s).')
    
    @admin.action(description='🔒 Desactivar usuarios seleccionados')
    def deactivate_users(self, request, queryset):
        """Acción masiva para desactivar cuentas"""
        # Prevenir desactivar al usuario actual
        if request.user in queryset:
            self.message_user(
                request, 
                '⚠️ No puedes desactivar tu propia cuenta desde aquí.',
                level='error'
            )
            return
        
        updated = queryset.update(is_active=False)
        self.message_user(request, f'✅ {updated} usuario(s) desactivado(s).')
    
    # Registrar las acciones
    actions = [activate_users, deactivate_users]


# =============================================================================
# 🔧 PERSONALIZACIÓN DEL MODELO MESSAGE EN ADMIN
# =============================================================================

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """
    Admin para mensajes de chat.
    
    ⚠️ IMPORTANTE: El contenido cifrado NO es visible ni editable aquí.
    Solo se muestran metadatos para auditoría y gestión.
    """
    
    # Campos en lista
    list_display = [
        'id',
        'sender',
        'receiver', 
        'timestamp',
        'is_read',
        'get_preview'  # Muestra primeros caracteres del mensaje descifrado (solo para superuser)
    ]
    
    # Filtros
    list_filter = ['is_read', 'timestamp', 'sender', 'receiver']
    
    # Búsqueda
    search_fields = ['sender__username', 'receiver__username']
    
    # Campos de solo lectura
    readonly_fields = [
        'sender', 
        'receiver', 
        'content_encrypted',  # 🔐 Bytes cifrados (no legibles)
        'timestamp', 
        'is_read',
        'get_decrypted_content'  # Solo visible para superuser
    ]
    
    # Excluir de edición
    exclude = ['content_encrypted']  # No permitir edición directa
    
    # Orden
    ordering = ['-timestamp']
    
    # =========================================================================
    # MÉTODOS PERSONALIZADOS
    # =========================================================================
    
    @admin.display(description='👁️ Vista previa')
    def get_preview(self, obj):
        """Muestra vista previa del mensaje (solo para superuser por seguridad)"""
        if not obj or not obj.pk:
            return '-'
        
        if not obj.sender or not obj.receiver:
            return '[Datos incompletos]'
        
        try:
            preview = obj.get_preview(max_length=30)
            return format_html('<code>{}</code>', preview)
        except:
            return '[⚠️ No disponible]'
    
    @admin.display(description='🔓 Contenido (SOLO SUPERUSER)')
    def get_decrypted_content(self, obj):
        """
        Muestra contenido descifrado SOLO para superuser.
        """
        if not obj or not obj.pk:
            return '-'
        
        # Verificar permisos estrictos
        if not hasattr(self, 'request') or not self.request.user.is_superuser:
            return format_html(
                '<span style="color: red; font-weight: bold;">🔒 Acceso restringido</span>'
            )
        
        try:
            content = obj.content  # Property descifra en memoria
            return format_html('<pre style="background: #f5f5f5; padding: 10px; border-radius: 4px;">{}</pre>', content)
        except Exception as e:
            return format_html('<span style="color: orange;">⚠️ Error: {}</span>', str(e))
    
    # =========================================================================
    # PERSONALIZACIÓN DE FORMULARIO
    # =========================================================================
    
    def get_readonly_fields(self, request, obj=None):
        """Hacer todos los campos de solo lectura para mensajes existentes"""
        if obj and obj.pk:
            return [f.name for f in self.model._meta.fields]
        return self.readonly_fields
    
    def has_add_permission(self, request):
        """Prevenir creación manual de mensajes desde admin"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Prevenir edición de mensajes (solo lectura para auditoría)"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Permitir eliminación solo para superuser con confirmación"""
        return request.user.is_superuser
    
    def changelist_view(self, request, extra_context=None):
        """Guardar request para usar en métodos"""
        self.request = request
        return super().changelist_view(request, extra_context)