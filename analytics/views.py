
from django.db.models import Count, OuterRef, Q, Subquery
from django.http import JsonResponse
from django.shortcuts import render

from django.contrib.auth import get_user_model
from django.utils import timezone 

from accounts.decorators import staff_required
from requests_app.models import SupportRequest
from monitoring.models import ReplacementRequest
from trees.models import FruitSpecies


from accounts.decorators import user_required
from core.constants import (
    HARVEST_CHOICES,
    HEALTH_CHOICES,
)
from monitoring.models import MonitoringRecord
from trees.models import Tree


def _latest_harvest_subquery():
    return (
        MonitoringRecord.objects
        .filter(tree=OuterRef("pk"))
        .order_by("-observed_at")
        .values("harvest_range")[:1]
    )


def _group_counts(qs, field):
    return [
        {"name": r[field] or "—", "count": r["count"]}
        for r in (
            qs.exclude(**{field: ""})
              .values(field)
              .annotate(count=Count("id"))
              .order_by("-count")
        )
    ]


# ---------- normal user ----------

@user_required
def user_dashboard(request):
    trees = Tree.objects.filter(owner=request.user)
    counts = trees.aggregate(
        tree_count=Count("id"),
        healthy=Count("id", filter=Q(health_status="healthy")),
        sick=Count("id", filter=Q(health_status="sick")),
        dead=Count("id", filter=Q(health_status="dead")),
        unknown=Count("id", filter=Q(health_status="unknown")),
    )

    trees_annotated = trees.annotate(latest_harvest=Subquery(_latest_harvest_subquery()))
    harvesting = (
        trees_annotated
        .exclude(latest_harvest__isnull=True)
        .exclude(latest_harvest="none")
        .count()
    )

    recent_monitorings = (
        MonitoringRecord.objects
        .filter(tree__owner=request.user)
        .select_related("tree", "tree__species", "moderator")
        .order_by("-observed_at")[:10]
    )

    recent_trees = trees.select_related("species").order_by("-created_at")[:6]

    notifications = []
    for t in trees.filter(is_dead=True).order_by("-updated_at")[:5]:
        notifications.append({
            "id": f"dead-{t.id}",
            "text": f"{t.species.name} was marked dead by a moderator.",
            "type": "danger",
            "created_at": t.updated_at.isoformat(),
        })
    for t in trees.filter(health_status="sick").order_by("-updated_at")[:5]:
        notifications.append({
            "id": f"sick-{t.id}",
            "text": f"{t.species.name} is marked sick — see suggestions.",
            "type": "warning",
            "created_at": t.updated_at.isoformat(),
        })

    context = {
        "summary": {
            "tree_count": counts["tree_count"],
            "healthy": counts["healthy"],
            "sick": counts["sick"],
            "dead": counts["dead"],
            "unknown": counts["unknown"],
            "harvesting_count": harvesting,
        },
        "recent_monitorings": [
            {
                "id": m.id,
                "tree_id": m.tree_id,
                "species_name": m.tree.species.name,
                "status": m.status,
                "harvest_range": m.harvest_range,
                "observed_at": m.observed_at.isoformat(),
                "suggestion": m.suggestion,
            }
            for m in recent_monitorings
        ],
        "notifications": notifications,
        "recent_trees": [
            {
                "id": t.id,
                "species_name": t.species.name,
                "photo_url": t.photo.url if t.photo else "",
                "health_status": t.health_status,
            }
            for t in recent_trees
        ],
    }
    return render(request, "user/dashboard.html", context)


@user_required
def user_analytics(request):
    trees = Tree.objects.filter(owner=request.user)

    counts = trees.aggregate(
        total_trees=Count("id"),
        healthy=Count("id", filter=Q(health_status="healthy")),
        sick=Count("id", filter=Q(health_status="sick")),
        dead=Count("id", filter=Q(health_status="dead")),
        species_count=Count("species_id", distinct=True),
    )

    trees_annotated = trees.annotate(latest_harvest=Subquery(_latest_harvest_subquery()))
    harvesting = (
        trees_annotated
        .exclude(latest_harvest__isnull=True)
        .exclude(latest_harvest="none")
        .count()
    )

    by_species = [
        {"name": r["species__name"], "count": r["count"]}
        for r in trees.values("species__name").annotate(count=Count("id")).order_by("-count")
    ]

    by_health = [
        {"name": r["health_status"] or "unknown", "count": r["count"]}
        for r in trees.values("health_status").annotate(count=Count("id"))
    ]

    by_province = _group_counts(trees, "province")
    by_district = _group_counts(trees, "district")

    harvest_rows = (
        trees_annotated
        .values("latest_harvest")
        .annotate(count=Count("id"))
    )
    harvest_map = {r["latest_harvest"] or "none": r["count"] for r in harvest_rows}
    harvest_distribution = [
        {"name": label, "count": harvest_map.get(code, 0)}
        for code, label in HARVEST_CHOICES
    ]

    context = {
        "kpis": {
            "total_trees": counts["total_trees"],
            "healthy": counts["healthy"],
            "sick": counts["sick"],
            "dead": counts["dead"],
            "harvesting": harvesting,
            "species_count": counts["species_count"],
        },
        "by_species": by_species,
        "by_health": by_health,
        "by_province": by_province,
        "by_district": by_district,
        "harvest_distribution": harvest_distribution,
        "api_ai_urls": {
            "predict_health": "/api/ai/predict-health/<id>/",
            "predict_harvest": "/api/ai/predict-harvest/<id>/",
            "ask": "/api/ai/ask/",
        },
    }
    return render(request, "user/analytics.html", context)


def api_public_analytics(request):
    """GET /api/public/analytics/?level=province|district|sector|cell"""
    level = request.GET.get("level", "province")
    allowed = {"province", "district", "sector", "cell"}
    if level not in allowed:
        return JsonResponse({"error": "invalid level"}, status=400)

    rows = (
        Tree.objects
        .exclude(**{level: ""})
        .values(level)
        .annotate(count=Count("id"))
        .order_by("-count")
    )
    return JsonResponse({
        "level": level,
        "rows": [{"name": r[level], "count": r["count"]} for r in rows],
    })

@staff_required
def manage_dashboard(request):
    User = get_user_model()

    counts = Tree.objects.aggregate(
        trees=Count("id"),
        healthy=Count("id", filter=Q(health_status="healthy")),
        sick=Count("id", filter=Q(health_status="sick")),
        dead=Count("id", filter=Q(health_status="dead")),
    )

    summary = {
        "trees": counts["trees"],
        "users": User.objects.filter(role="user").count(),
        "moderators": User.objects.filter(role="moderator").count(),
        "species": FruitSpecies.objects.count(),
        "open_requests": SupportRequest.objects.filter(status="open").count(),
        "pending_replacements": ReplacementRequest.objects.filter(status="pending").count(),
        "dead_trees": counts["dead"],
    }

    recent_requests = (
        SupportRequest.objects
        .select_related("sender")
        .order_by("-created_at")[:5]
    )
    recent_monitorings = (
        MonitoringRecord.objects
        .select_related("tree", "tree__species", "moderator")
        .order_by("-observed_at")[:5]
    )
    recent_replacements = (
        ReplacementRequest.objects
        .select_related("tree", "tree__species", "requested_by")
        .order_by("-created_at")[:5]
    )
    dead_trees = (
        Tree.objects
        .filter(is_dead=True)
        .select_related("species")
        .order_by("-updated_at")[:10]
    )

    context = {
        "summary": summary,
        "recent_requests": [
            {
                "id": r.id,
                "sender_name": r.sender.full_name or r.sender.username,
                "subject": r.subject,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
            }
            for r in recent_requests
        ],
        "recent_monitorings": [
            {
                "id": m.id,
                "tree_id": m.tree_id,
                "species_name": m.tree.species.name,
                "status": m.status,
                "moderator_name": (m.moderator.full_name or m.moderator.username) if m.moderator else "—",
                "observed_at": m.observed_at.isoformat(),
            }
            for m in recent_monitorings
        ],
        "recent_replacements": [
            {
                "id": r.id,
                "tree_id": r.tree_id,
                "species_name": r.tree.species.name,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
            }
            for r in recent_replacements
        ],
        "dead_trees": [
            {
                "id": t.id,
                "species_name": t.species.name,
                "district": t.district,
                "marked_dead_at": t.updated_at.isoformat(),
            }
            for t in dead_trees
        ],
    }
    return render(request, "manage/dashboard.html", context)


@staff_required
def manage_analytics(request):
    trees = Tree.objects.all()

    counts = trees.aggregate(
        total_trees=Count("id"),
        healthy=Count("id", filter=Q(health_status="healthy")),
        sick=Count("id", filter=Q(health_status="sick")),
        dead=Count("id", filter=Q(health_status="dead")),
        species_count=Count("species_id", distinct=True),
    )

    trees_annotated = trees.annotate(latest_harvest=Subquery(_latest_harvest_subquery()))
    harvesting = (
        trees_annotated
        .exclude(latest_harvest__isnull=True)
        .exclude(latest_harvest="none")
        .count()
    )

    by_species = [
        {"name": r["species__name"], "count": r["count"]}
        for r in trees.values("species__name").annotate(count=Count("id")).order_by("-count")
    ]
    by_health = [
        {"name": r["health_status"] or "unknown", "count": r["count"]}
        for r in trees.values("health_status").annotate(count=Count("id"))
    ]
    by_province = _group_counts(trees, "province")
    by_district = _group_counts(trees, "district")

    harvest_rows = (
        trees_annotated
        .values("latest_harvest")
        .annotate(count=Count("id"))
    )
    harvest_map = {r["latest_harvest"] or "none": r["count"] for r in harvest_rows}
    harvest_distribution = [
        {"name": label, "count": harvest_map.get(code, 0)}
        for code, label in HARVEST_CHOICES
    ]

    context = {
        "kpis": {
            "total_trees": counts["total_trees"],
            "healthy": counts["healthy"],
            "sick": counts["sick"],
            "dead": counts["dead"],
            "harvesting": harvesting,
            "species_count": counts["species_count"],
        },
        "by_species": by_species,
        "by_health": by_health,
        "by_province": by_province,
        "by_district": by_district,
        "harvest_distribution": harvest_distribution,
        "api_ai_urls": {
            "predict_health": "/api/ai/predict-health/<id>/",
            "predict_harvest": "/api/ai/predict-harvest/<id>/",
            "ask": "/api/ai/ask/",
        },
    }
    return render(request, "manage/analytics.html", context)