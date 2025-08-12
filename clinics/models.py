from django.db import models
from django.contrib.auth import get_user_model
from django.utils.timezone import now

User = get_user_model()


class Clinic(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address_line1 = models.CharField(max_length=255, blank=True, null=True)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=50,blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    country = models.CharField(max_length=50, blank=True, null=True)
    contact_person_name = models.CharField(max_length=100, blank=True, null=True)
    contact_person_role = models.CharField(max_length=100, blank=True, null=True)
    email_address = models.EmailField(blank=True, null=True)
    agreement_signed = models.BooleanField(default=False)
    agreement_file = models.FileField(upload_to="agreements/", blank=True, null=True)
    license_status = models.CharField(max_length=50, default="Active")
    clinic_logo = models.ImageField(upload_to="clinic_logos/", blank=True, null=True)
    internal_notes = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="clinics_created")
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'clinics'