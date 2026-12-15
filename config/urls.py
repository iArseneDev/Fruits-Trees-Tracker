from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("public.urls")),
    path("", include("accounts.urls")),
    path("", include("trees.urls")),
    path("", include("monitoring.urls")),
    path("", include("requests_app.urls")),
    path("", include("analytics.urls")),
    path("", include("api_ai.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)