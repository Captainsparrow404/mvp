from django.shortcuts import redirect
from django.contrib import messages

class RoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            if not hasattr(request.user, 'role') or not request.user.role:
                messages.error(request, 'User role not properly configured')
                return redirect('logout')

            # Prevent access to wrong dashboard
            if 'neuvii-admin' in request.path and request.user.role.name != 'neuvii_admin':
                return redirect('login')
            elif 'clinic-admin' in request.path and request.user.role.name != 'clinic_admin':
                return redirect('login')

        response = self.get_response(request)
        return response