from django.contrib import admin
from .models import Parent, Therapist, Child, Task, Goal, Assignment

@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'number_of_children', 'clinic', 'created_at']
    list_filter = ['clinic', 'created_at']
    search_fields = ['user__full_name', 'user__email', 'phone_number']

@admin.register(Therapist)
class TherapistAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'specialization', 'clinic', 'created_at']
    list_filter = ['clinic', 'created_at']
    search_fields = ['user__full_name', 'user__email', 'specialization']

@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ['name', 'date_of_birth', 'parent', 'therapist', 'clinic', 'created_at']
    list_filter = ['clinic', 'therapist', 'created_at']
    search_fields = ['name', 'parent__user__full_name']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title', 'description']

@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['title', 'child', 'created_by', 'created_at']
    list_filter = ['created_at', 'created_by']
    search_fields = ['title', 'child__name']

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['task', 'goal', 'assigned_date', 'status', 'completed_date']
    list_filter = ['status', 'assigned_date', 'completed_date']
    search_fields = ['task__title', 'goal__child__name']