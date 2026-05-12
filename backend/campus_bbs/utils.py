from rest_framework.response import Response

def format_response(data=None, code=0, message="ok", status=200):
    """
    统一后端响应格式
    """
    return Response({
        "code": code,
        "message": message,
        "data": data
    }, status=status)