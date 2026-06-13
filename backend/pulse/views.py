import json

from django.core.cache import cache
from rest_framework.response import Response
from rest_framework.views import APIView

from .tasks import PULSE_CACHE_KEY


class CampusPulseView(APIView):
    def get(self, request):
        raw = cache.get(PULSE_CACHE_KEY)
        data = json.loads(raw) if raw else []
        return Response(data)
