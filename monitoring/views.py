# monitoring/views.py
import json

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from accounts.decorators import staff_required, staff_api_required, user_required
from core.constants import (
    HARVEST_CHOICES,
    HEALTH_CHOICES,
    MAP_CENTER_LAT,
    MAP_CENTER_LNG,
)
from core.utils import nearby_trees
from trees.models import FruitSpecies, Tree

from .forms import ReplacementForm
from .models import MonitoringRecord, ReplacementRequest


# ---------- user side ----------

@user_required
def user_monitoring(request):
    trees = Tree.objects.filter(owner=request.user).select_related("species")

    # attach latest harvest per tree
    tree_rows = []
    for t in trees:
        latest = t.monitorings.order_by("-observed_at").first()
        tree_rows.append({
            "id": t.id,
            "species_name": t.species.name,
            "health_status": t.health_status,
            "harvest_range": latest.harvest_range if latest else "none",
            "last_monitored_at": latest.observed_at.isoformat() if latest else None,
        })

    timeline = (
        MonitoringRecord.objects
        .filter(tree__owner=request.user)
        .select_related("tree", "tree__species")
        .order_by("-observed_at")[:50]
    )

    context = {
        "trees": tree_rows,
        "timeline": [
            {
                "id": m.id,
                "tree_id": m.tree_id,
                "species_name": m.tree.species.name,
                "status": m.status,
                "harvest_range": m.harvest_range,
                "suggestion": m.suggestion,
                "observed_at": m.observed_at.isoformat(),
            }
            for m in timeline
        ],
    }
    return render(request, "user/monitoring.html", context)


# ---------- moderator / admin: the GPS monitoring page ----------

@staff_required
def moderator_monitoring(request):
    recent = (
        MonitoringRecord.objects
        .select_related("tree", "tree__species", "moderator")
        .order_by("-observed_at")[:10]
    )

    context = {
        "map_center": {"lat": MAP_CENTER_LAT, "lng": MAP_CENTER_LNG},
        "api_nearby_trees_url": "/api/nearby-trees/",
        "api_monitoring_add_url": "/api/monitoring/add/",
        "nearby_trees": [],   # filled by JS after GPS
        "recent_records": [
            {
                "id": m.id,
                "tree_id": m.tree_id,
                "species_name": m.tree.species.name,
                "status": m.status,
                "observed_at": m.observed_at.isoformat(),
                "moderator_name": (m.moderator.full_name or m.moderator.username) if m.moderator else "—",
            }
            for m in recent
        ],
        "status_choices": [c[0] for c in HEALTH_CHOICES],
        "harvest_choices": [{"code": c[0], "label": c[1]} for c in HARVEST_CHOICES],
    }
    return render(request, "manage/monitoring.html", context)


@staff_api_required
def api_nearby_trees(request):
    try:
        lat = float(request.GET.get("lat"))
        lng = float(request.GET.get("lng"))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "lat and lng required"}, status=400)

    radius = float(request.GET.get("radius", 50))
    results = nearby_trees(lat, lng, radius_m=radius)

    trees = []
    for tree, dist in results:
        trees.append({
            "id": tree.id,
            "species_name": tree.species.name,
            "lat": tree.latitude,
            "lng": tree.longitude,
            "distance_m": round(dist, 1),
            "health_status": tree.health_status,
            "is_dead": tree.is_dead,
            "photo_url": tree.photo.url if tree.photo else "",
            "owner_name": tree.owner.full_name or tree.owner.username,
        })
    return JsonResponse({"ok": True, "trees": trees})


@staff_api_required
@require_http_methods(["POST"])
def api_monitoring_add(request):
    try:
        data = json.loads(request.body or "{}")
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    tree_id = data.get("tree_id")
    status = data.get("status")
    harvest_range = data.get("harvest_range", "none")
    suggestion = (data.get("suggestion") or "").strip()
    note = (data.get("note") or "").strip()

    valid_status = {c[0] for c in HEALTH_CHOICES}
    valid_harvest = {c[0] for c in HARVEST_CHOICES}

    if not tree_id or status not in valid_status:
        return JsonResponse({"ok": False, "error": "tree_id and valid status required"}, status=400)
    if harvest_range not in valid_harvest:
        harvest_range = "none"

    try:
        tree = Tree.objects.get(pk=tree_id)
    except Tree.DoesNotExist:
        return JsonResponse({"ok": False, "error": "Tree not found"}, status=404)

    record = MonitoringRecord.objects.create(
        tree=tree,
        moderator=request.user,
        status=status,
        harvest_range=harvest_range,
        suggestion=suggestion,
        note=note,
    )

    # response echoes the new tree health so the map can update inline
    tree.refresh_from_db()
    return JsonResponse({
        "ok": True,
        "record_id": record.id,
        "tree_id": tree.id,
        "new_health_status": tree.health_status,
        "new_is_dead": tree.is_dead,
    })


# ---------- moderator / admin: replacement flow ----------

@staff_required
def replacement_list(request):
    qs = (
        ReplacementRequest.objects
        .select_related("tree", "tree__species", "requested_by", "replacement_species")
        .all()
    )
    status = request.GET.get("status") or ""
    if status in {"pending", "approved", "rejected", "completed"}:
        qs = qs.filter(status=status)

    context = {
        "requests": [
            {
                "id": r.id,
                "tree_id": r.tree_id,
                "species_name": r.tree.species.name,
                "requested_by_name": (r.requested_by.full_name or r.requested_by.username) if r.requested_by else "—",
                "status": r.status,
                "reason": r.reason,
                "replacement_species_name": r.replacement_species.name if r.replacement_species else None,
                "created_at": r.created_at.isoformat(),
            }
            for r in qs[:100]
        ],
        "filters": {"status": status or None},
    }
    return render(request, "manage/replacements_list.html", context)


@staff_required
@require_http_methods(["GET", "POST"])
def replacement_new(request, tree_pk):
    tree = get_object_or_404(Tree.objects.select_related("species"), pk=tree_pk)

    if not tree.is_dead:
        messages.error(request, "Only dead trees can be replaced.")
        return redirect("manage_tree_detail", pk=tree.pk)

    if tree.replacement_requests.filter(status__in=["pending", "approved"]).exists():
        messages.info(request, "A replacement request already exists for this tree.")
        return redirect("manage_tree_detail", pk=tree.pk)

    if request.method == "POST":
        form = ReplacementForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.tree = tree
            req.requested_by = request.user
            req.save()
            messages.success(request, "Replacement request created.")
            return redirect("manage_tree_detail", pk=tree.pk)
    else:
        form = ReplacementForm()

    context = {
        "form": form,
        "tree": {"id": tree.id, "species_name": tree.species.name},
        "species_list": [{"id": s.id, "name": s.name}
                         for s in FruitSpecies.objects.order_by("name")],
    }
    return render(request, "manage/replacement_form.html", context)


@staff_required
@require_http_methods(["POST"])
def replacement_direct(request, tree_pk):
    """
    Moderator replaces a dead tree immediately:
    creates a new Tree at the same coordinates (with same or chosen species)
    and links old.replaced_by -> new.
    """
    old = get_object_or_404(Tree, pk=tree_pk)

    if not old.is_dead:
        messages.error(request, "Only dead trees can be replaced.")
        return redirect("manage_tree_detail", pk=old.pk)
    if old.replaced_by_id is not None:
        messages.info(request, "This tree has already been replaced.")
        return redirect("manage_tree_detail", pk=old.pk)

    species_id = request.POST.get("species_id") or old.species_id
    if not FruitSpecies.objects.filter(pk=species_id).exists():
        species_id = old.species_id

    new_tree = Tree(
        owner=old.owner,
        species_id=species_id,
        latitude=old.latitude,
        longitude=old.longitude,
        province=old.province,
        district=old.district,
        sector=old.sector,
        cell=old.cell,
        recorded_by=request.user,
    )
    try:
        new_tree.save()
    except ValidationError as e:
        messages.error(request, "; ".join(e.messages))
        return redirect("manage_tree_detail", pk=old.pk)

    old.replaced_by = new_tree
    old.save(update_fields=["replaced_by", "updated_at"])

    messages.success(request, "Tree replaced. New tree recorded.")
    return redirect("manage_tree_detail", pk=new_tree.pk)