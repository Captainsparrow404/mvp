from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError
from .models import User

@receiver(pre_save, sender=User)
def limit_neuvii_admin_users(sender, instance, **kwargs):
    """
    Signal to restrict the number of neuvii_admin users to 1.
    """
    if instance.role and instance.role.name == 'neuvii_admin':
        # Check if this is a new user or an existing user being updated
        if instance.pk is None:  # New user
            existing_admins = User.objects.filter(role__name='neuvii_admin').count()
            if existing_admins >= 1:
                raise ValidationError("Only one neuvii_admin user is allowed.")
        else:  # Existing user being updated
            # Allow updates to existing neuvii_admin user
            existing_user = User.objects.get(pk=instance.pk)
            if existing_user.role.name != 'neuvii_admin':
                # User is changing role to neuvii_admin
                existing_admins = User.objects.filter(role__name='neuvii_admin').count()
                if existing_admins >= 1:
                    raise ValidationError("Only one neuvii_admin user is allowed.")
