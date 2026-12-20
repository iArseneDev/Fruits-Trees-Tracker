# trees/views.py
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from accounts.decorators import staff_required, admin_required
from .forms import ManageTreeForm, SpeciesForm
from accounts.decorators import user_required
from core.constants import MIN_TREE_DISTANCE_METERS
from core.utils import find_conflicting_tree, haversine_m

from .forms import TreeForm
from .models import FruitSpecies, Tree


def _species_list():
    return [{"id": s.id, "name": s.name} for s in FruitSpecies.objects.all().order_by("name")]


def _latest_harvest_range(tree):
    latest = tree.monitorings.order_by("-observed_at").first()
    return latest.harvest_range if latest else "none"


# ---------- normal user pages ----------

@user_required
def user_tree_list(request):
    qs = Tree.objects.filter(owner=request.user).select_related("species")

    species_id = request.GET.get("species") or ""
    health = request.GET.get("health") or ""
    q = (request.GET.get("q") or "").strip()

    if species_id.isdigit():
        qs = qs.filter(species_id=int(species_id))
    if health:
        qs = qs.filter(health_status=health)
    if q:
        qs = qs.filter(species__name__icontains=q)

    paginator = Paginator(qs, 12)
    page = paginator.get_page(request.GET.get("page"))

    trees = []
    for t in page:
        trees.append({
            "id": t.id,
            "species_id": t.species_id,
            "species_name": t.species.name,
            "photo_url": t.photo.url if t.photo else "",
            "lat": t.latitude,
            "lng": t.longitude,
            "health_status": t.health_status,
            "harvest_range": _latest_harvest_range(t),
            "planted_at": t.planted_at.isoformat() if t.planted_at else None,
            "district": t.district,
            "sector": t.sector,
            "is_dead": t.is_dead,
        })

    context = {
        "trees": trees,
        "filters": {
            "species_id": int(species_id) if species_id.isdigit() else None,
            "health": health or None,
            "q": q or None,
        },
        "species_list": _species_list(),
        "pagination": {
            "page": page.number,
            "num_pages": paginator.num_pages,
            "total": paginator.count,
        },
    }
    return render(request, "user/trees_list.html", context)


@user_required
@require_http_methods(["GET", "POST"])
def tree_add(request):
    if request.method == "POST":
        form = TreeForm(request.POST, request.FILES)
        if form.is_valid():
            tree = form.save(commit=False)
            tree.owner = request.user
            tree.recorded_by = request.user
            try:
                tree.save() 
            except ValidationError as e:
                for msg in e.messages:
                    form.add_error(None, msg)
            else:
                messages.success(request, "Tree recorded successfully.")
                return redirect("tree_detail", pk=tree.pk)
    else:
        form = TreeForm()

    context = {
        "form": form,
        "species_list": _species_list(),
        "min_distance_meters": MIN_TREE_DISTANCE_METERS,
        "api_check_distance_url": "/api/check-distance/",
    }
    return render(request, "user/tree_add.html", context)


@user_required
def tree_detail(request, pk):
    tree = get_object_or_404(
        Tree.objects.select_related("species", "owner"),
        pk=pk,
        owner=request.user,
    )
    monitorings = tree.monitorings.select_related("moderator").all()

    context = {
        "tree": {
            "id": tree.id,
            "species_id": tree.species_id,
            "species_name": tree.species.name,
            "photo_url": tree.photo.url if tree.photo else "",
            "lat": tree.latitude,
            "lng": tree.longitude,
            "health_status": tree.health_status,
            "is_dead": tree.is_dead,
            "planted_at": tree.planted_at.isoformat() if tree.planted_at else None,
            "province": tree.province,
            "district": tree.district,
            "sector": tree.sector,
            "cell": tree.cell,
            "owner_name": tree.owner.full_name or tree.owner.username,
            "created_at": tree.created_at.isoformat(),
        },
        "monitorings": [
            {
                "id": m.id,
                "status": m.status,
                "harvest_range": m.harvest_range,
                "suggestion": m.suggestion,
                "note": m.note,
                "observed_at": m.observed_at.isoformat(),
                "moderator_name": (m.moderator.full_name or m.moderator.username) if m.moderator else "—",
                "photo_url": m.photo.url if m.photo else "",
            }
            for m in monitorings
        ],
        "can_monitor": False,
        "can_request_replacement": tree.is_dead,
        "replacement_requests": [
            {
                "id": r.id,
                "status": r.status,
                "reason": r.reason,
                "created_at": r.created_at.isoformat(),
            }
            for r in tree.replacement_requests.all()
        ],
    }
    return render(request, "user/tree_detail.html", context)


def api_check_distance(request):
    """GET /api/check-distance/?lat=&lng=  →  {ok, nearest_m, conflict_tree_id}"""
    try:
        lat = float(request.GET.get("lat"))
        lng = float(request.GET.get("lng"))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "lat and lng are required numbers."}, status=400)

    conflict = find_conflicting_tree(lat, lng)
    if conflict:
        return JsonResponse({
            "ok": False,
            "nearest_m": round(haversine_m(lat, lng, conflict.latitude, conflict.longitude), 1),
            "conflict_tree_id": conflict.id,
        })
    return JsonResponse({"ok": True, "nearest_m": None, "conflict_tree_id": None})


def api_species(request):
    """GET /api/species/  →  [{id, name}, ...]"""
    return JsonResponse({"species": _species_list()})


def api_tree_detail(request, pk):
    """GET /api/tree/<pk>/  →  compact tree detail for moderator/JS use"""
    tree = get_object_or_404(Tree.objects.select_related("species", "owner"), pk=pk)
    return JsonResponse({
        "id": tree.id,
        "species_id": tree.species_id,
        "species_name": tree.species.name,
        "lat": tree.latitude,
        "lng": tree.longitude,
        "health_status": tree.health_status,
        "is_dead": tree.is_dead,
        "photo_url": tree.photo.url if tree.photo else "",
        "owner_name": tree.owner.full_name or tree.owner.username,
        "district": tree.district,
    })


def api_public_trees(request):
    """GET /api/public/trees/  →  markers for the public map"""
    qs = Tree.objects.select_related("species").all()
    species_id = request.GET.get("species")
    if species_id and species_id.isdigit():
        qs = qs.filter(species_id=int(species_id))

    data = [
        {
            "id": t.id,
            "lat": t.latitude,
            "lng": t.longitude,
            "species_id": t.species_id,
            "species_name": t.species.name,
            "icon": t.species.icon,
            "health_status": t.health_status,
            "photo_url": t.photo.url if t.photo else "",
        }
        for t in qs
    ]
    return JsonResponse({"trees": data})

@staff_required
def manage_trees(request):
    qs = Tree.objects.select_related("species", "owner")

    species_id = request.GET.get("species") or ""
    health = request.GET.get("health") or ""
    owner_id = request.GET.get("owner") or ""
    q = (request.GET.get("q") or "").strip()

    if species_id.isdigit():
        qs = qs.filter(species_id=int(species_id))
    if health:
        qs = qs.filter(health_status=health)
    if owner_id.isdigit():
        qs = qs.filter(owner_id=int(owner_id))
    if q:
        qs = qs.filter(species__name__icontains=q)

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get("page"))

    trees = [
        {
            "id": t.id,
            "species_id": t.species_id,
            "species_name": t.species.name,
            "owner_id": t.owner_id,
            "owner_name": t.owner.full_name or t.owner.username,
            "photo_url": t.photo.url if t.photo else "",
            "lat": t.latitude,
            "lng": t.longitude,
            "health_status": t.health_status,
            "is_dead": t.is_dead,
            "district": t.district,
            "sector": t.sector,
            "created_at": t.created_at.isoformat(),
        }
        for t in page
    ]

    User = get_user_model()
    owners = [{"id": u.id, "name": u.full_name or u.username}
              for u in User.objects.filter(role="user").order_by("full_name", "username")]

    context = {
        "trees": trees,
        "filters": {
            "species_id": int(species_id) if species_id.isdigit() else None,
            "health": health or None,
            "owner_id": int(owner_id) if owner_id.isdigit() else None,
            "q": q or None,
        },
        "species_list": _species_list(),
        "owners": owners,
        "pagination": {
            "page": page.number,
            "num_pages": paginator.num_pages,
            "total": paginator.count,
        },
        "can_add_tree": True,
        "can_mark_dead": True,
    }
    return render(request, "manage/trees_list.html", context)


@staff_required
@require_http_methods(["GET", "POST"])
def manage_tree_add(request):
    if request.method == "POST":
        form = ManageTreeForm(request.POST, request.FILES)
        if form.is_valid():
            tree = form.save(commit=False)
            tree.recorded_by = request.user
            try:
                tree.save()
            except ValidationError as e:
                for msg in e.messages:
                    form.add_error(None, msg)
            else:
                messages.success(request, "Tree recorded.")
                return redirect("manage_tree_detail", pk=tree.pk)
    else:
        form = ManageTreeForm()

    context = {
        "form": form,
        "species_list": _species_list(),
        "min_distance_meters": MIN_TREE_DISTANCE_METERS,
        "api_check_distance_url": "/api/check-distance/",
    }
    return render(request, "manage/tree_add.html", context)


@staff_required
def manage_tree_detail(request, pk):
    tree = get_object_or_404(Tree.objects.select_related("species", "owner"), pk=pk)

    monitorings = tree.monitorings.select_related("moderator").all()
    has_pending = tree.replacement_requests.filter(status__in=["pending", "approved"]).exists()

    context = {
        "tree": {
            "id": tree.id,
            "species_id": tree.species_id,
            "species_name": tree.species.name,
            "photo_url": tree.photo.url if tree.photo else "",
            "lat": tree.latitude,
            "lng": tree.longitude,
            "health_status": tree.health_status,
            "is_dead": tree.is_dead,
            "planted_at": tree.planted_at.isoformat() if tree.planted_at else None,
            "province": tree.province,
            "district": tree.district,
            "sector": tree.sector,
            "cell": tree.cell,
            "owner_id": tree.owner_id,
            "owner_name": tree.owner.full_name or tree.owner.username,
            "recorded_by_name": (tree.recorded_by.full_name or tree.recorded_by.username) if tree.recorded_by else "—",
            "created_at": tree.created_at.isoformat(),
            "replaced_by_id": tree.replaced_by_id,
        },
        "monitorings": [
            {
                "id": m.id,
                "status": m.status,
                "harvest_range": m.harvest_range,
                "suggestion": m.suggestion,
                "note": m.note,
                "observed_at": m.observed_at.isoformat(),
                "moderator_name": (m.moderator.full_name or m.moderator.username) if m.moderator else "—",
                "photo_url": m.photo.url if m.photo else "",
            }
            for m in monitorings
        ],
        "replacement_requests": [
            {
                "id": r.id,
                "status": r.status,
                "reason": r.reason,
                "created_at": r.created_at.isoformat(),
            }
            for r in tree.replacement_requests.all()
        ],
        "can_monitor": True,
        "can_request_replacement": tree.is_dead and not has_pending,
        "can_replace_directly": tree.is_dead and tree.replaced_by_id is None,
    }
    return render(request, "manage/tree_detail.html", context)


# ---------- moderator / admin: species CRUD ----------

@staff_required
def species_list(request):
    from django.db.models import Count

    species = (
        FruitSpecies.objects
        .annotate(tree_count=Count("tree"))
        .order_by("name")
    )
    context = {
        "species": [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "icon": s.icon,
                "icon_url": s.icon_url,
                "tree_count": s.tree_count,
                "created_at": s.created_at.isoformat(),
            }
            for s in species
        ],
        "can_add": request.user.role == "admin",
    }
    return render(request, "manage/species_list.html", context)


@admin_required
@require_http_methods(["GET", "POST"])
def species_add(request):
    if request.method == "POST":
        form = SpeciesForm(request.POST, request.FILES)
        if form.is_valid():
            species = form.save(commit=False)
            species.created_by = request.user
            species.save()
            messages.success(request, "Species added.")
            return redirect("species_list")
    else:
        form = SpeciesForm()

    return render(request, "manage/species_form.html", {"form": form})