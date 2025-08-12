from django.contrib import admin
from .models import Clinic

@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'state', 'contact_person_name', 'license_status', 'created_at']
    list_filter = ['license_status', 'state', 'created_at']
    search_fields = ['name', 'city', 'contact_person_name', 'email_address']
    readonly_fields = ['created_at']