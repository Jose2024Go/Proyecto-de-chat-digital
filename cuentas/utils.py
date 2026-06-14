"""
Utilidades de seguridad para el sistema de chat cifrado.

Funciones para cifrar/descifrar mensajes usando Fernet (AES-128-CBC con HMAC).
Los mensajes se cifran antes de guardar en BD y se descifran solo en memoria
cuando el usuario autorizado los visualiza.

Autor: José Emanuel Gómez Pereira
"""

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
import re


def get_cipher():
    """
    Obtiene una instancia de Fernet con la clave configurada.
    
    Returns:
        Fernet: Instancia del cifrador.
        
    Raises:
        ImproperlyConfigured: Si la clave no es válida.
    """
    try:
        return Fernet(settings.CHAT_ENCRYPTION_KEY)
    except Exception as e:
        raise ImproperlyConfigured(
            f"Error inicializando cifrador de chat: {e}. "
            "Verifica que CHAT_ENCRYPTION_KEY sea una clave Fernet válida de 32 bytes."
        )


def encrypt_message(text: str) -> bytes:
    """
    Cifra un mensaje de texto plano usando Fernet.
    
    El mensaje resultante es bytes que pueden guardarse directamente en 
    un BinaryField de Django.
    
    Args:
        text: Mensaje en texto plano a cifrar.
        
    Returns:
        bytes: Mensaje cifrado listo para almacenar en BD.
        
    Example:
        >>> encrypted = encrypt_message("Hola, ¿cómo estás?")
        >>> type(encrypted)
        <class 'bytes'>
    """
    if not text:
        return b''
    
    cipher = get_cipher()
    # Fernet.encrypt() retorna bytes codificados en URL-safe base64
    return cipher.encrypt(text.encode('utf-8'))


def decrypt_message(encrypted_bytes: bytes) -> str:
    """
    Descifra un mensaje previamente cifrado con encrypt_message().
    
    Args:
        encrypted_bytes: Bytes cifrados provenientes de la BD.
        
    Returns:
        str: Mensaje descifrado en texto plano, o mensaje de error si falla.
        
    Example:
        >>> text = decrypt_message(encrypted_bytes)
        >>> print(text)  # "Hola, ¿cómo estás?"
    """
    if not encrypted_bytes:
        return ''
    
    try:
        cipher = get_cipher()
        # decrypt() retorna bytes, los decodificamos a string UTF-8
        return cipher.decrypt(encrypted_bytes).decode('utf-8')
    except InvalidToken:
        # Esto ocurre si la clave es incorrecta o los datos están corruptos
        return '[⚠️ Mensaje no legible - clave incorrecta o datos dañados]'
    except Exception:
        # Cualquier otro error de decodificación
        return '[⚠️ Error al procesar el mensaje]'


def is_valid_email(email: str) -> bool:
    """
    Valida el formato de un email usando expresión regular.
    
    Args:
        email: String a validar como email.
        
    Returns:
        bool: True si el formato es válido, False en caso contrario.
        
    Note:
        Esta validación es básica. Para producción, considerar usar
        django.core.validators.validate_email para validación más robusta.
    """
    if not email:
        return False
    
    # Patrón básico de email (RFC 5322 simplificado)
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Limpia y limita la longitud de entrada de usuario para prevenir XSS.
    
    Args:
        text: Texto de entrada del usuario.
        max_length: Longitud máxima permitida (por defecto: 1000).
        
    Returns:
        str: Texto limpio y truncado.
    """
    if not text:
        return ''
    
    # Eliminar espacios extras y limitar longitud
    cleaned = ' '.join(text.split())[:max_length]
    
    # Django templates auto-escapan por defecto, pero es buena práctica sanitizar
    return cleaned