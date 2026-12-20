# requests_app/views.py
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from accounts.decorators import user_required

from .forms import SupportRequestForm
from .models import SupportRequest

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from accounts.decorators import staff_required

from .forms import AnswerForm
from .models import SupportRequest

FAQS = [
    {"q": "How do I add a tree?", "a": "Open My Trees and click 'Add tree'."},
    {"q": "Why was my location rejected?", "a": "Trees must be at least 4 metres apart."},
    {"q": "What does 'dead' mean?", "a": "A moderator has marked the tree as dead after monitoring."},
    {"q": "How do I get a dead tree replaced?",
     "a": "Open the tree's detail page — a 'request replacement' button appears when the tree is dead."},
]


def _my_requests(user):
    return [
        {
            "id": r.id,
            "subject": r.subject,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
            "answer": r.answer,
        }
        for r in SupportRequest.objects.filter(sender=user).order_by("-created_at")
    ]


@user_required
@require_http_methods(["GET", "POST"])
def user_help(request):
    if request.method == "POST":
        form = SupportRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.sender = request.user
            req.save()
            messages.success(request, "Your question has been sent to the team.")
            return redirect("user_help")
    else:
        form = SupportRequestForm()

    context = {
        "faqs": FAQS,
        "form": form,
        "my_requests": _my_requests(request.user),
        "success": False,     # flashes via messages on redirect
    }
    return render(request, "user/help.html", context)


@user_required
@require_http_methods(["POST"])
def user_request_new(request):
    """POST-only endpoint, same behavior as the help form submit."""
    form = SupportRequestForm(request.POST)
    if form.is_valid():
        req = form.save(commit=False)
        req.sender = request.user
        req.save()
        messages.success(request, "Your question has been sent.")
    else:
        messages.error(request, "Please fill in both subject and message.")
    return redirect("user_help")

@staff_required
def manage_requests(request):
    qs = SupportRequest.objects.select_related("sender", "answered_by")

    status = request.GET.get("status") or ""
    q = (request.GET.get("q") or "").strip()

    if status in {"open", "answered", "closed"}:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(subject__icontains=q) | Q(message__icontains=q))

    counts = {
        "open": SupportRequest.objects.filter(status="open").count(),
        "answered": SupportRequest.objects.filter(status="answered").count(),
        "closed": SupportRequest.objects.filter(status="closed").count(),
    }

    context = {
        "requests": [
            {
                "id": r.id,
                "sender_name": r.sender.full_name or r.sender.username,
                "subject": r.subject,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
                "answered_by_name": (r.answered_by.full_name or r.answered_by.username) if r.answered_by else None,
            }
            for r in qs[:200]
        ],
        "filters": {"status": status or None, "q": q or None},
        "counts": counts,
    }
    return render(request, "manage/requests_list.html", context)


@staff_required
@require_http_methods(["GET", "POST"])
def manage_request_detail(request, pk):
    req = get_object_or_404(
        SupportRequest.objects.select_related("sender", "answered_by"),
        pk=pk,
    )

    if request.method == "POST":
        form = AnswerForm(request.POST)
        if form.is_valid():
            req.answer = form.cleaned_data["answer"]
            req.status = form.cleaned_data["status"]
            req.answered_by = request.user
            req.answered_at = timezone.now()
            req.save()
            messages.success(request, "Answer saved.")
            return redirect("manage_requests")
    else:
        form = AnswerForm(initial={"answer": req.answer, "status": req.status})

    context = {
        "request": {
            "id": req.id,
            "sender_name": req.sender.full_name or req.sender.username,
            "sender_email": req.sender.email,
            "subject": req.subject,
            "message": req.message,
            "status": req.status,
            "answer": req.answer,
            "answered_by_name": (req.answered_by.full_name or req.answered_by.username) if req.answered_by else None,
            "answered_at": req.answered_at.isoformat() if req.answered_at else None,
            "created_at": req.created_at.isoformat(),
        },
        "form": form,
    }
    return render(request, "manage/request_detail.html", context)