from django import forms
from .models import Clinic
from users.models import User
from roles.models import Role


class ClinicForm(forms.ModelForm):
    class Meta:
        model = Clinic
        fields = [
            'name', 'address_line1', 'address_line2', 'city', 'state', 'country',
            'contact_person_name', 'contact_person_role', 'email_address',
            'agreement_signed', 'agreement_file', 'license_status', 'clinic_logo',
            'internal_notes'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line2': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person_role': forms.TextInput(attrs={'class': 'form-control'}),
            'email_address': forms.EmailInput(attrs={'class': 'form-control'}),
            'agreement_signed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'license_status': forms.TextInput(attrs={'class': 'form-control'}),
            'internal_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class ClinicAdminForm(forms.ModelForm):
    clinic = forms.ModelChoiceField(queryset=Clinic.objects.all(), widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['email', 'full_name', 'clinic']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = Role.objects.get(name='clinic_admin')
        if commit:
            # Generate random password
            from users.utils import generate_random_password
            password = generate_random_password()
            user.set_password(password)
            user.save()
            # Send password reset email
            from users.utils import send_password_reset_email
            send_password_reset_email(user)
        return user