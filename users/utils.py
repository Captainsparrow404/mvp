import secrets
import string
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.urls import reverse
from django.conf import settings


def generate_random_password(length=12):
    """Generate a random password"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def send_password_reset_email(user, request=None):
    """Send password reset email to newly created user"""
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))

    # Create reset link (you'll need to implement password reset views)
    reset_url = f"{settings.SITE_URL if hasattr(settings, 'SITE_URL') else 'http://127.0.0.1:8000'}/reset/{uid}/{token}/"

    subject = 'Welcome to Neuvii Therapy Platform'
    message = f"""
    Hello {user.full_name},

    Your account has been created on Neuvii Therapy Platform.

    Please click the following link to set your password:
    {reset_url}

    Role: {user.role.name}
    Email: {user.email}

    Best regards,
    Neuvii Therapy Team
    """

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
