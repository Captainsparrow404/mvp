from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.core.mail import send_mail
from clinics.models import Clinic


class Role(models.Model):
    """Model for user roles"""

    name = models.CharField(
        max_length=50,
        unique=True,
        help_text='Role name (e.g., neuvii_admin, clinic_admin, therapist, parent)'
    )
    description = models.TextField(
        blank=True,
        help_text='Detailed description of the role and its permissions'
    )
    permissions = models.JSONField(
        default=dict,
        help_text='JSON field to store role-specific permissions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
        ordering = ['name']

    def __str__(self):
        return self.name

    @classmethod
    def get_default_permissions(cls):
        """Return default permissions for each role"""
        return {
            'neuvii_admin': {
                'can_manage_clinics': True,
                'can_manage_users': True,
                'can_assign_roles': True,
                'can_view_all_data': True
            },
            'clinic_admin': {
                'can_manage_clinic_users': True,
                'can_assign_therapists': True,
                'can_view_clinic_data': True
            },
            'therapist': {
                'can_manage_assignments': True,
                'can_view_assigned_children': True,
                'can_create_tasks': True
            },
            'parent': {
                'can_view_child_progress': True,
                'can_communicate_with_therapist': True
            }
        }


class CustomUserManager(BaseUserManager):
    """Custom user manager for handling user creation"""

    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError('Users must have an email address')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model"""

    email = models.EmailField(
        'Email Address',
        unique=True,
        error_messages={
            'unique': 'A user with that email already exists.',
        }
    )
    full_name = models.CharField('Full Name', max_length=255)
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        null=True,
        related_name='users'
    )
    clinic = models.ForeignKey(
        'clinics.Clinic',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )

    # User Status
    is_active = models.BooleanField(
        'Active Status',
        default=True,
        help_text='Designates whether this user should be treated as active.'
    )
    is_staff = models.BooleanField(
        'Staff Status',
        default=False,
        help_text='Designates whether the user can log into the admin site.'
    )

    # Timestamps
    date_joined = models.DateTimeField('Date Joined', default=timezone.now)
    last_login = models.DateTimeField('Last Login', null=True, blank=True)

    # Additional fields
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True
    )

    # Login field and required fields
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    # Manager
    objects = CustomUserManager()

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['full_name', 'email']

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    def clean(self):
        super().clean()
        self.email = self.email.lower()

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        """Return the first part of the full name"""
        return self.full_name.split()[0]

    def email_user(self, subject, message, from_email=None, **kwargs):
        """Send an email to this user"""
        send_mail(subject, message, from_email, [self.email], **kwargs)

    @property
    def role_name(self):
        """Get the role name of the user"""
        return self.role.name if self.role else None

    @property
    def clinic_name(self):
        """Get the clinic name of the user"""
        return self.clinic.name if self.clinic else None

    def has_role_permission(self, permission):
        """Check if user has specific permission based on their role"""
        if not self.role or not self.role.permissions:
            return False
        return self.role.permissions.get(permission, False)


class UserProfile(models.Model):
    """Extended user profile information"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    # Additional profile fields
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    emergency_contact = models.CharField(max_length=255, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)

    # Preferences
    notification_preferences = models.JSONField(default=dict)
    theme_preference = models.CharField(
        max_length=20,
        choices=[('light', 'Light'), ('dark', 'Dark')],
        default='light'
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"Profile for {self.user.full_name}"


class UserActivity(models.Model):
    """Model to track user activities"""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    action = models.CharField(max_length=255)
    target_model = models.CharField(max_length=100)
    target_id = models.IntegerField(null=True, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.full_name} - {self.action} - {self.timestamp}"


class PasswordReset(models.Model):
    """Model for handling password reset tokens"""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_resets'
    )
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Password Reset'
        verbose_name_plural = 'Password Resets'
        ordering = ['-created_at']

    def __str__(self):
        return f"Password reset for {self.user.email}"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    def mark_as_used(self):
        self.used = True
        self.save()