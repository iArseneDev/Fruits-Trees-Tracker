# accounts/views.py
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import LoginForm, SignupForm

from django.db.models import Count
from django.contrib.auth import get_user_model

from accounts.decorators import admin_required, staff_required, user_required

from .forms import ProfileForm


@require_http_methods(["GET", "POST"])
def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("user_dashboard")
    else:
        form = SignupForm()

    return render(request, "public/signup.html", {"form": form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        if request.user.role in ("admin", "moderator"):
            return redirect("manage_dashboard")   
        return redirect("user_dashboard")

    error = None
    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data["user"]
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.full_name or user.username}!")
            if user.role in ("admin", "moderator"):
                return redirect("manage_dashboard")  
            return redirect("user_dashboard")
        else:
            error = "Invalid username or password."
    else:
        form = LoginForm()

    return render(request, "public/login.html", {
        "form": form,
        "error": error,
        "next": next_url,
    })


@require_http_methods(["POST"])
def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


@user_required
@require_http_methods(["GET", "POST"])
def user_settings(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your settings have been saved.")
            return redirect("user_settings")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "user/settings.html", {
        "form": form,
        "saved": request.method == "POST" and not form.errors,
        "errors": dict(form.errors) if form.errors else None,
    })


@staff_required
@require_http_methods(["GET", "POST"])
def manage_settings(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your settings have been saved.")
            return redirect("manage_settings")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "manage/settings.html", {
        "form": form,
        "saved": request.method == "POST" and not form.errors,
        "errors": dict(form.errors) if form.errors else None,
    })


@admin_required
def manage_users(request):
    User = get_user_model()
    qs = (
        User.objects
        .annotate(tree_count=Count("trees"))
        .order_by("-created_at")
    )

    role = request.GET.get("role") or ""
    q = (request.GET.get("q") or "").strip()

    if role in {"admin", "moderator", "user"}:
        qs = qs.filter(role=role)
    if q:
        qs = qs.filter(
            Q(username__icontains=q)
            | Q(email__icontains=q)
            | Q(full_name__icontains=q)
        )

    context = {
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "email": u.email,
                "phone": u.phone,
                "role": u.role,
                "user_type": u.user_type,
                "tree_count": u.tree_count,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat(),
            }
            for u in qs[:300]
        ],
        "filters": {"role": role or None, "q": q or None},
        "counts": {
            "admin": User.objects.filter(role="admin").count(),
            "moderator": User.objects.filter(role="moderator").count(),
            "user": User.objects.filter(role="user").count(),
        },
    }
    return render(request, "manage/users_list.html", context)


@admin_required
@require_http_methods(["POST"])
def manage_user_toggle(request, pk):
    """Admin can activate / deactivate a user account."""
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)

    if user.pk == request.user.pk:
        messages.error(request, "You can't deactivate your own account.")
        return redirect("manage_users")

    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])
    messages.success(
        request,
        f"{user.username} is now {'active' if user.is_active else 'inactive'}."
    )
    return redirect("manage_users")