from django import forms
from .models import Parent, Therapist, Child, Task, Goal, Assignment
from users.models import User
from roles.models import Role


class ParentForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    full_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Parent
        fields = ['phone_number', 'number_of_children']
        widgets = {
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'number_of_children': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.clinic = kwargs.pop('clinic', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        parent = super().save(commit=False)
        if commit:
            # Create user first
            user = User.objects.create(
                email=self.cleaned_data['email'],
                full_name=self.cleaned_data['full_name'],
                role=Role.objects.get(name='parent'),
                clinic=self.clinic
            )
            # Generate random password
            from users.utils import generate_random_password, send_password_reset_email
            password = generate_random_password()
            user.set_password(password)
            user.save()

            parent.user = user
            parent.clinic = self.clinic
            parent.save()

            # Send password reset email
            send_password_reset_email(user)
        return parent


class TherapistForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    full_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Therapist
        fields = ['phone_number', 'specialization']
        widgets = {
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.clinic = kwargs.pop('clinic', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        therapist = super().save(commit=False)
        if commit:
            # Create user first
            user = User.objects.create(
                email=self.cleaned_data['email'],
                full_name=self.cleaned_data['full_name'],
                role=Role.objects.get(name='therapist'),
                clinic=self.clinic
            )
            # Generate random password
            from users.utils import generate_random_password, send_password_reset_email
            password = generate_random_password()
            user.set_password(password)
            user.save()

            therapist.user = user
            therapist.clinic = self.clinic
            therapist.save()

            # Send password reset email
            send_password_reset_email(user)
        return therapist


class ChildForm(forms.ModelForm):
    class Meta:
        model = Child
        fields = ['name', 'date_of_birth', 'parent', 'therapist']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'parent': forms.Select(attrs={'class': 'form-control'}),
            'therapist': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.clinic = kwargs.pop('clinic', None)
        super().__init__(*args, **kwargs)
        if self.clinic:
            self.fields['parent'].queryset = Parent.objects.filter(clinic=self.clinic)
            self.fields['therapist'].queryset = Therapist.objects.filter(clinic=self.clinic)


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['child', 'title', 'description']
        widgets = {
            'child': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        self.therapist = kwargs.pop('therapist', None)
        super().__init__(*args, **kwargs)
        if self.therapist:
            # Only show children assigned to this therapist
            self.fields['child'].queryset = Child.objects.filter(therapist=self.therapist)


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['goal', 'task', 'assigned_date']
        widgets = {
            'goal': forms.Select(attrs={'class': 'form-control'}),
            'task': forms.Select(attrs={'class': 'form-control'}),
            'assigned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }