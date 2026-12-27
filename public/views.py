# public/views.py
from django.shortcuts import render

from core.constants import MAP_CENTER_LAT, MAP_CENTER_LNG


def home(request):
    context = {
        "stats": {
            "total_trees": 0,
            "total_species": 0,
            "total_users": 0,
            "total_sectors": 0,
        },
        "featured_species": [],
        "recent_trees": [],
        "is_authenticated": request.user.is_authenticated,
        "user_role": getattr(request.user, "role", None),
    }
    return render(request, "public/home.html", context)


def map_view(request):
    context = {
        "species_list": [],
        "map_center": {"lat": MAP_CENTER_LAT, "lng": MAP_CENTER_LNG},
        "api_trees_url": "/api/public/trees/",
        "api_analytics_url": "/api/public/analytics/",
        "quick_stats": {
            "total_trees": 0,
            "by_species": [],
            "by_province": [],
            "by_district": [],
            "by_sector": [],
            "by_cell": [],
        },
    }
    return render(request, "public/map.html", context)