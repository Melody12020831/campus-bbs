from rest_framework.response import Response
from rest_framework.views import APIView

from .utils import generate_campus_pulse


class CampusPulseView(APIView):
    def get(self, request):
        return Response(generate_campus_pulse())
