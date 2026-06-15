from rest_framework.response import Response
from rest_framework.views import APIView

from .utils import generate_campus_pulse


class CampusPulseView(APIView):
    """校园热点词云 API"""

    def get(self, request):
        """获取近24小时校园热词"""
        return Response(generate_campus_pulse())
