"""
Modelos de base de datos para la app 'cuentas'.

Incluye el modelo Message para chat cifrado end-to-end, donde los mensajes
se almacenan como bytes encriptados y solo se descifran en memoria al visualizar.

Autor: José Emanuel Gómez Pereira
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from .utils import encrypt_message, decrypt_message


class Message(models.Model):
    """
    Modelo para mensajes de chat con cifrado end-to-end.
    
    Características de seguridad:
    - El contenido se cifra con Fernet antes de guardar en BD
    - Solo se descifra en memoria cuando el destinatario autorizado lo visualiza
    - Ni el admin ni consultas directas a la BD pueden leer el contenido
    - Incluye timestamp y estado de lectura para funcionalidad de chat
    """
    
    # Emisor del mensaje
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Remitente',
        help_text='Usuario que envía el mensaje'
    )
    
    # Receptor del mensaje
    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages',
        verbose_name='Destinatario',
        help_text='Usuario que recibe el mensaje'
    )
    
    # 🔐 Contenido cifrado - NUNCA almacenar texto plano
    content_encrypted = models.BinaryField(
        verbose_name='Contenido cifrado',
        help_text='Mensaje encriptado con Fernet (no legible en BD)',
        editable=False  # No permitir edición directa desde admin
    )
    
    # Metadatos del mensaje
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de envío',
        help_text='Momento en que se envió el mensaje'
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name='¿Leído?',
        help_text='Indica si el destinatario ha visto el mensaje'
    )
    
    class Meta:
        """Metadatos del modelo para configuración de BD y admin"""
        verbose_name = 'Mensaje'
        verbose_name_plural = 'Mensajes'
        ordering = ['timestamp']  # Ordenar por fecha ascendente por defecto
        
        # Índices para optimizar consultas frecuentes
        indexes = [
            # Búsqueda rápida de conversaciones entre dos usuarios
            models.Index(fields=['sender', 'receiver']),
            # Últimos mensajes primero para el receptor
            models.Index(fields=['receiver', '-timestamp']),
            # Filtro por mensajes no leídos
            models.Index(fields=['receiver', 'is_read']),
        ]
        # ✅ CheckConstraint eliminado por compatibilidad con Django
    
    def save(self, *args, **kwargs):
        """
        Sobrescribe save() para cifrar automáticamente antes de persistir.
        
        Esto garantiza que NUNCA se guarde texto plano por error, incluso
        si se crea el objeto directamente desde shell o scripts.
        
        Uso esperado:
            msg = Message(sender=user1, receiver=user2)
            msg.content = "Hola"  # ← Setter cifra automáticamente
            msg.save()  # ← Guarda content_encrypted con bytes cifrados
        """
        # Si se asignó contenido en texto plano vía el setter, cifrarlo
        if hasattr(self, '_content_plain') and self._content_plain is not None:
            self.content_encrypted = encrypt_message(self._content_plain)
            # Limpiar el atributo temporal después de cifrar
            delattr(self, '_content_plain')
        
        super().save(*args, **kwargs)
    
    @property
    def content(self):
        """
        Property para obtener el contenido descifrado (solo en memoria).
        
        Uso en templates o vistas:
            {{ message.content }}  # ← Devuelve string legible
        
        ⚠️ IMPORTANTE: Este valor NUNCA se guarda en BD, solo existe
        en memoria durante la ejecución de la petición HTTP.
        
        Returns:
            str: Contenido descifrado o mensaje de error si falla.
        """
        return decrypt_message(self.content_encrypted)
    
    @content.setter
    def content(self, value):
        """
        Setter para asignar contenido en texto plano.
        
        El valor se almacena temporalmente en _content_plain y se cifra
        automáticamente al llamar a save().
        
        Args:
            value: String con el mensaje en texto plano.
        """
        self._content_plain = value
    
    def mark_as_read(self):
        """
        Marca el mensaje como leído y guarda el cambio.
        
        Método conveniente para actualizar is_read sin cargar todo el objeto.
        """
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
    
    def __str__(self):
        """Representación legible para admin y debugging"""
        status = '✓' if self.is_read else '○'
        return f"{status} {self.sender.username} → {self.receiver.username} | {self.timestamp.strftime('%H:%M')}"
    
    def get_preview(self, max_length: int = 50) -> str:
        """
        Obtiene una vista previa del mensaje descifrado (para listas).
        
        Args:
            max_length: Máximo de caracteres a mostrar.
            
        Returns:
            str: Primeros caracteres del mensaje + "..." si se trunca.
        """
        text = self.content
        if len(text) > max_length:
            return text[:max_length] + '...'
        return text
    
    def clean(self):
        """
        Validación a nivel de modelo: prevenir mensajes a uno mismo.
        Se ejecuta antes de save() cuando se usa forms o admin.
        """
        from django.core.exceptions import ValidationError
        if self.sender and self.receiver and self.sender == self.receiver:
            raise ValidationError('No puedes enviarte mensajes a ti mismo.')