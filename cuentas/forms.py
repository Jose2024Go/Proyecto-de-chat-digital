"""
Formularios para la app 'cuentas'.

Incluye formularios para registro con email, edición de perfil,
gestión admin de usuarios y envío de mensajes de chat.

Autor: José Emanuel Gómez Pereira
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .utils import is_valid_email, sanitize_input
from .models import Message


class CustomUserCreationForm(UserCreationForm):
    """
    Formulario de registro con email obligatorio y validaciones personalizadas.
    
    Extiende UserCreationForm de Django para añadir:
    - Campo email requerido con validación de formato único
    - Mensajes de ayuda personalizados
    - Validación de fortaleza de contraseña heredada de Django
    """
    
    email = forms.EmailField(
        required=True,
        max_length=254,
        help_text='Requerido. Ingresa un email válido para recuperación de cuenta y notificaciones.',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'ejemplo@correo.com',
            'autocomplete': 'email'
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario',
                'autocomplete': 'username',
                'maxlength': 150
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Contraseña (mín. 8 caracteres)',
                'autocomplete': 'new-password'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Confirmar contraseña',
                'autocomplete': 'new-password'
            }),
        }
    
    def clean_username(self):
        """Validar que el username no contenga caracteres inválidos"""
        username = self.cleaned_data.get('username', '').strip()
        
        if len(username) < 3:
            raise ValidationError('El nombre de usuario debe tener al menos 3 caracteres.')
        
        if not username.isalnum() and '_' not in username:
            raise ValidationError('Solo se permiten letras, números y guiones bajos.')
        
        return username
    
    def clean_email(self):
        """Validar formato y unicidad del email"""
        email = self.cleaned_data.get('email', '').strip().lower()
        
        if not is_valid_email(email):
            raise ValidationError('Ingresa un correo electrónico válido.')
        
        if User.objects.filter(email=email).exists():
            raise ValidationError('Este correo electrónico ya está registrado.')
        
        return email
    
    def clean_password2(self):
        """Validar que las contraseñas coincidan (extiende validación de Django)"""
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise ValidationError('Las contraseñas no coinciden.')
        
        return password2


class UserProfileForm(UserChangeForm):
    """
    Formulario para que usuarios editen su propio perfil.
    
    Características:
    - Excluye el campo password (solo se cambia vía flujo dedicado)
    - Valida unicidad de email (excepto para el usuario actual)
    - Permite editar nombre, apellido y email
    """
    
    # 🔒 Excluir campo password: los usuarios NO pueden cambiarlo desde aquí
    password = None
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario',
                'readonly': 'readonly'  # Username no editable por seguridad
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre (opcional)',
                'maxlength': 150
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellido (opcional)',
                'maxlength': 150
            }),
        }
    
    def clean_email(self):
        """Validar que el email sea único (excluyendo al usuario actual)"""
        email = self.cleaned_data.get('email', '').strip().lower()
        
        if not is_valid_email(email):
            raise ValidationError('Ingresa un correo electrónico válido.')
        
        # Verificar unicidad excluyendo al usuario actual
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Este correo electrónico ya está en uso por otro usuario.')
        
        return email
    
    def clean_username(self):
        """Prevenir cambio de username por seguridad"""
        # Retornar el valor original, ignorando cualquier intento de cambio
        return self.instance.username


class AdminUserEditForm(forms.ModelForm):
    """
    Formulario para que administradores editen usuarios del sistema.
    
    Permite gestionar:
    - Datos personales (username, email, nombres)
    - Estado de cuenta (is_active: activar/desactivar login)
    - Rol de administrador (is_staff: acceso al panel admin)
    
    🔒 Excluye explícitamente password: solo el usuario o flujo de recuperación puede cambiarlo.
    """
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff')
        labels = {
            'is_active': 'Cuenta activa',
            'is_staff': 'Rol de administrador'
        }
        help_texts = {
            'is_active': 'Si se desmarca, el usuario no podrá iniciar sesión. Sus datos se conservan.',
            'is_staff': 'Permite acceso al panel de administración de Django y funciones privilegiadas.',
            'email': 'Correo para recuperación de cuenta y notificaciones del sistema.'
        }
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario',
                'readonly': 'readonly'
            }),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        """Personalizar labels y ayuda para campos booleanos"""
        super().__init__(*args, **kwargs)
        self.fields['is_active'].label = '✅ Cuenta activa'
        self.fields['is_staff'].label = '👑 Es administrador'
    
    def clean_email(self):
        """Validar formato y unicidad del email"""
        email = self.cleaned_data.get('email', '').strip().lower()
        
        if not is_valid_email(email):
            raise ValidationError('Ingresa un correo electrónico válido.')
        
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Este correo electrónico ya está registrado.')
        
        return email
    
    def clean(self):
        """Validación a nivel de formulario"""
        cleaned_data = super().clean()
        
        # Prevenir que se desactive el último admin activo
        is_active = cleaned_data.get('is_active')
        is_staff = cleaned_data.get('is_staff')
        
        if self.instance.pk:  # Solo para usuarios existentes
            if is_active is False and is_staff is True:
                # Contar admins activos restantes
                active_admins = User.objects.filter(
                    is_staff=True, 
                    is_active=True
                ).exclude(pk=self.instance.pk).count()
                
                if active_admins == 0:
                    raise ValidationError(
                        'No se puede desactivar el último administrador activo. '
                        'Primero asigna rol admin a otro usuario.'
                    )
        
        return cleaned_data


class MessageForm(forms.Form):
    """
    Formulario para enviar mensajes en el chat cifrado.
    
    Validaciones:
    - Contenido no vacío
    - Longitud máxima (configurable en settings)
    - Sanitización básica de entrada
    """
    
    content = forms.CharField(
        label='Mensaje',
        max_length=1000,  # Coincide con CHAT_MESSAGE_MAX_LENGTH en settings
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Escribe tu mensaje...',
            'class': 'form-control',
            'autocomplete': 'off'  # Prevenir autocompletado en chat
        }),
        help_text='Máximo 1000 caracteres. Los mensajes se cifran antes de enviar.'
    )
    
    def clean_content(self):
        """Validar y sanitizar el contenido del mensaje"""
        content = self.cleaned_data.get('content', '').strip()
        
        if len(content) < 1:
            raise ValidationError('El mensaje no puede estar vacío.')
        
        if len(content) > 1000:
            raise ValidationError('El mensaje excede el límite de 1000 caracteres.')
        
        # Sanitizar entrada (aunque Django templates auto-escapan)
        return sanitize_input(content, max_length=1000)


class PasswordChangeForm(forms.Form):
    """
    Formulario para que usuarios cambien su propia contraseña.
    
    Flujo seguro:
    1. Verificar contraseña actual
    2. Validar nueva contraseña con políticas de Django
    3. Confirmar coincidencia
    4. Actualizar con set_password() (encripta automáticamente)
    """
    
    old_password = forms.CharField(
        label='Contraseña actual',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'current-password'
        })
    )
    
    new_password1 = forms.CharField(
        label='Nueva contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password'
        }),
        help_text='Mínimo 8 caracteres, no común, no similar a tus datos personales.'
    )
    
    new_password2 = forms.CharField(
        label='Confirmar nueva contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password'
        })
    )
    
    def __init__(self, user, *args, **kwargs):
        """Recibir el usuario para validar contraseña actual"""
        self.user = user
        super().__init__(*args, **kwargs)
    
    def clean_old_password(self):
        """Verificar que la contraseña actual sea correcta"""
        old_password = self.cleaned_data.get('old_password')
        
        if not self.user.check_password(old_password):
            raise ValidationError('La contraseña actual no es correcta.')
        
        return old_password
    
    def clean_new_password2(self):
        """Validar coincidencia y políticas de contraseña"""
        new_password1 = self.cleaned_data.get('new_password1')
        new_password2 = self.cleaned_data.get('new_password2')
        
        if new_password1 and new_password2 and new_password1 != new_password2:
            raise ValidationError('Las nuevas contraseñas no coinciden.')
        
        # Validar políticas de Django (longitud, complejidad, etc.)
        from django.contrib.auth.password_validation import validate_password
        if new_password1:
            validate_password(new_password1, user=self.user)
        
        return new_password2
    
    def save(self, commit=True):
        """Actualizar la contraseña del usuario"""
        new_password = self.cleaned_data['new_password1']
        
        # set_password() encripta automáticamente con PBKDF2
        self.user.set_password(new_password)
        
        if commit:
            self.user.save(update_fields=['password'])
        
        return self.user