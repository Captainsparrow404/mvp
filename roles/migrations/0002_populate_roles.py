from django.db import migrations


def populate_roles(apps, schema_editor):
    Role = apps.get_model('roles', 'Role')

    roles_data = [
        {'name': 'neuvii_admin', 'description': 'Neuvii platform administrator'},
        {'name': 'clinic_admin', 'description': 'Clinic administrator'},
        {'name': 'therapist', 'description': 'Therapist user'},
        {'name': 'parent', 'description': 'Parent user'},
    ]

    for role_data in roles_data:
        Role.objects.get_or_create(
            name=role_data['name'],
            defaults={'description': role_data['description']}
        )


def reverse_populate_roles(apps, schema_editor):
    Role = apps.get_model('roles', 'Role')
    Role.objects.filter(
        name__in=['neuvii_admin', 'clinic_admin', 'therapist', 'parent']
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('roles', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(populate_roles, reverse_populate_roles),
    ]
