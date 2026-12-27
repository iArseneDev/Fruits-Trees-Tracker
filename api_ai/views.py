# api_ai/views.py
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


def ai_predict_health(request, tree_pk):
    return JsonResponse({
        "tree_id": tree_pk,
        "prediction": None,
        "confidence": None,
        "model_version": "stub-0.0",
        "generated_at": timezone.now().isoformat(),
        "note": "AI model not yet implemented",
    })


def ai_predict_harvest(request, tree_pk):
    return JsonResponse({
        "tree_id": tree_pk,
        "harvest_range": None,
        "confidence": None,
        "model_version": "stub-0.0",
        "generated_at": timezone.now().isoformat(),
    })


@csrf_exempt
@require_POST
def ai_ask(request):
    # Expected body: {"question": "..."}
    return JsonResponse({
        "answer": "AI assistant not yet available.",
        "sources": [],
        "generated_at": timezone.now().isoformat(),
    })