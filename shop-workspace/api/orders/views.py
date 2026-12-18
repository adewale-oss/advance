import json
import os

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import services


@csrf_exempt
@require_POST
def create_order(request):
    data = json.loads(request.body)
    order = services.create_order(data["customer"], data["total"])
    return JsonResponse({"id": order.id, "total": str(order.total)}, status=201)
