# accounts/decorators.py
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse 
from core.constants import ROLE_ADMIN, ROLE_MODERATOR, ROLE_USER


def _deny(request, message="You don't have permission to view this page."):
    """
    If the user is logged out → send them to the login page.
    If the user is logged in but wrong role → 403.
    """
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    raise PermissionDenied(message)


def role_required(*roles):
    """
    Usage:
        @role_required(ROLE_ADMIN)
        @role_required(ROLE_MODERATOR, ROLE_ADMIN)
        @role_required(ROLE_USER)
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role not in roles:
                raise PermissionDenied("You don't have permission to view this page.")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


# --- shortcuts for readability ---

def user_required(view_func):
    """Only normal users (farmer / home)."""
    return role_required(ROLE_USER)(view_func)


def moderator_required(view_func):
    """Moderators only (admins are NOT allowed here)."""
    return role_required(ROLE_MODERATOR)(view_func)


def admin_required(view_func):
    """Admins only."""
    return role_required(ROLE_ADMIN)(view_func)


def staff_required(view_func):
    """Admins OR moderators — the back-office pages."""
    return role_required(ROLE_ADMIN, ROLE_MODERATOR)(view_func)


def _api_role_check(view_func, roles):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"ok": False, "error": "Authentication required"}, status=401)
        if request.user.role not in roles:
            return JsonResponse({"ok": False, "error": "Permission denied"}, status=403)
        return view_func(request, *args, **kwargs)
    return _wrapped

def staff_api_required(view_func):
    return _api_role_check(view_func, (ROLE_ADMIN, ROLE_MODERATOR))

def user_api_required(view_func):
    return _api_role_check(view_func, (ROLE_USER,))