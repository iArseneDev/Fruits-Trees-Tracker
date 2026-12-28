# api_ai/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path("api/ai/predict-health/<int:tree_pk>/", views.ai_predict_health, name="ai_predict_health"),
    path("api/ai/predict-harvest/<int:tree_pk>/", views.ai_predict_harvest, name="ai_predict_harvest"),
    path("api/ai/ask/", views.ai_ask, name="ai_ask"),
]