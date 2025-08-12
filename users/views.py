from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.http import HttpResponseForbidden
from django.utils import timezone
from clinics.models import Clinic
from clinics.forms import ClinicForm, ClinicAdminForm
from core.models import Parent, Therapist, Child, Task, Goal, Assignment
from core.forms import ParentForm, TherapistForm, ChildForm, TaskForm, GoalForm, AssignmentForm
from .models import User, Role
from datetime import datetime


@csrf_protect
def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect_to_dashboard(request.user)

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        if email and password:
            user = authenticate(request, username=email, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    return redirect_to_dashboard(user)
                else:
                    messages.error(request, 'Your account is inactive.')
            else:
                messages.error(request, 'Invalid email or password.')
        else:
            messages.error(request, 'Please provide both email and password.')

    return render(request, 'login.html')


def redirect_to_dashboard(user):
    """Redirect user to appropriate dashboard based on role"""
    role_redirects = {
        'neuvii_admin': '/neuvii-admin/dashboard/',
        'clinic_admin': '/clinic-admin/dashboard/',
        'therapist': '/therapist/dashboard/',
        'parent': '/parent/dashboard/',
    }

    if not hasattr(user, 'role') or not user.role or not user.role.name:
        messages.error(request, 'User role not properly configured')
        return redirect('logout')

    dashboard_url = role_redirects.get(user.role.name, '/login/')
    return redirect(dashboard_url)


def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


# NEUVII ADMIN VIEWS
@login_required
def neuvii_admin_dashboard(request):
    """Neuvii Admin Dashboard View"""
    if request.user.role.name != 'neuvii_admin':
        return redirect_to_dashboard(request.user)

    context = {
        'total_clinics': Clinic.objects.count(),
        'total_users': User.objects.count(),
        'active_clinics': Clinic.objects.filter(is_active=True).count(),
        'recent_clinics': Clinic.objects.order_by('-created_at')[:5],
        'recent_activities': get_recent_activities()
    }
    return render(request, 'neuvii_admin/dashboard.html', context)


@login_required
def create_clinic(request):
    """Create new clinic view"""
    if request.user.role.name != 'neuvii_admin':
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = ClinicForm(request.POST, request.FILES)
        if form.is_valid():
            clinic = form.save(commit=False)
            clinic.created_by = request.user
            clinic.save()
            messages.success(request, 'Clinic created successfully!')
            return redirect('neuvii_admin_dashboard')
    else:
        form = ClinicForm()

    return render(request, 'neuvii_admin/create_clinic.html', {'form': form})


@login_required
def create_clinic_admin(request):
    """Create clinic admin user view"""
    if request.user.role.name != 'neuvii_admin':
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = ClinicAdminForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = Role.objects.get(name='clinic_admin')
            user.save()
            messages.success(request, 'Clinic Admin created successfully!')
            return redirect('neuvii_admin_dashboard')
    else:
        form = ClinicAdminForm()

    return render(request, 'neuvii_admin/create_clinic_admin.html', {'form': form})


@login_required
def manage_users(request):
    """Manage all users view"""
    if request.user.role.name != 'neuvii_admin':
        return HttpResponseForbidden("Access denied")

    users = User.objects.all().order_by('role__name', 'full_name')
    return render(request, 'neuvii_admin/manage_users.html', {'users': users})


@login_required
def clinic_assignments(request):
    """Manage clinic assignments view"""
    if request.user.role.name != 'neuvii_admin':
        return HttpResponseForbidden("Access denied")

    clinics = Clinic.objects.all()
    return render(request, 'neuvii_admin/clinic_assignments.html', {'clinics': clinics})


# CLINIC ADMIN VIEWS
@login_required
def clinic_admin_dashboard(request):
    """Clinic Admin Dashboard View"""
    if request.user.role.name != 'clinic_admin':
        return redirect_to_dashboard(request.user)

    clinic = request.user.clinic
    if not clinic:
        messages.error(request, 'No clinic associated with this account')
        return redirect('logout')

    context = {
        'clinic': clinic,
        'total_parents': Parent.objects.filter(clinic=clinic).count(),
        'total_therapists': Therapist.objects.filter(clinic=clinic).count(),
        'total_children': Child.objects.filter(clinic=clinic).count(),
        'recent_children': Child.objects.filter(clinic=clinic).order_by('-created_at')[:5],
        'recent_activities': get_clinic_activities(clinic)
    }
    return render(request, 'clinic_admin/dashboard.html', context)


@login_required
def add_parent(request):
    """Add new parent view"""
    if request.user.role.name != 'clinic_admin':
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = ParentForm(request.POST, clinic=request.user.clinic)
        if form.is_valid():
            parent = form.save(commit=False)
            parent.clinic = request.user.clinic
            parent.user.role = Role.objects.get(name='parent')
            parent.save()
            messages.success(request, 'Parent added successfully!')
            return redirect('clinic_admin_dashboard')
    else:
        form = ParentForm(clinic=request.user.clinic)

    return render(request, 'clinic_admin/add_parent.html', {'form': form})


@login_required
def add_therapist(request):
    """Add new therapist view"""
    if request.user.role.name != 'clinic_admin':
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = TherapistForm(request.POST, clinic=request.user.clinic)
        if form.is_valid():
            therapist = form.save(commit=False)
            therapist.clinic = request.user.clinic
            therapist.user.role = Role.objects.get(name='therapist')
            therapist.save()
            messages.success(request, 'Therapist added successfully!')
            return redirect('clinic_admin_dashboard')
    else:
        form = TherapistForm(clinic=request.user.clinic)

    return render(request, 'clinic_admin/add_therapist.html', {'form': form})


@login_required
def add_child(request):
    """Add new child view"""
    if request.user.role.name != 'clinic_admin':
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = ChildForm(request.POST, clinic=request.user.clinic)
        if form.is_valid():
            child = form.save(commit=False)
            child.clinic = request.user.clinic
            child.save()
            messages.success(request, 'Child added successfully!')
            return redirect('clinic_admin_dashboard')
    else:
        form = ChildForm(clinic=request.user.clinic)

    return render(request, 'clinic_admin/add_child.html', {'form': form})


@login_required
def manage_assignments(request):
    """Manage therapist-child assignments view"""
    if request.user.role.name != 'clinic_admin':
        return HttpResponseForbidden("Access denied")

    clinic = request.user.clinic
    therapists = Therapist.objects.filter(clinic=clinic)
    children = Child.objects.filter(clinic=clinic)

    if request.method == 'POST':
        child_id = request.POST.get('child')
        therapist_id = request.POST.get('therapist')

        if child_id and therapist_id:
            child = get_object_or_404(Child, id=child_id, clinic=clinic)
            therapist = get_object_or_404(Therapist, id=therapist_id, clinic=clinic)
            child.therapist = therapist
            child.save()
            messages.success(request, 'Assignment updated successfully!')

    context = {
        'therapists': therapists,
        'children': children,
    }
    return render(request, 'clinic_admin/manage_assignments.html', context)


# Helper Functions
def get_recent_activities():
    """Get recent system-wide activities"""
    # Implement activity logging and retrieval
    return []


def get_clinic_activities(clinic):
    """Get recent activities for a specific clinic"""
    # Implement activity logging and retrieval for clinic
    return []


def log_activity(user, action, target=None):
    """Log user activity"""
    # Implement activity logging
    pass