from django.urls import path
from . import views

urlpatterns = [
    # Neuvii Admin URLs
    path('neuvii-admin/dashboard/', views.neuvii_admin_dashboard, name='neuvii_admin_dashboard'),
    path('neuvii-admin/create-clinic/', views.create_clinic, name='create_clinic'),
    path('neuvii-admin/create-clinic-admin/', views.create_clinic_admin, name='create_clinic_admin'),
    path('neuvii-admin/manage-users/', views.manage_users, name='manage_users'),
    path('neuvii-admin/clinic-assignments/', views.clinic_assignments, name='clinic_assignments'),

    # Clinic Admin URLs
    path('clinic-admin/dashboard/', views.clinic_admin_dashboard, name='clinic_admin_dashboard'),
    path('clinic-admin/add-parent/', views.add_parent, name='add_parent'),
    path('clinic-admin/add-therapist/', views.add_therapist, name='add_therapist'),
    path('clinic-admin/add-child/', views.add_child, name='add_child'),
    path('clinic-admin/manage-assignments/', views.manage_assignments, name='manage_assignments'),

    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]