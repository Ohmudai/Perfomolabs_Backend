from rest_framework.response import Response

def api_response(status=True, message="", data=None, errors=None, http_status=200):
    return Response({
        "status": status,
        "message": message,
        "data": data,
        "errors": errors
    }, status=http_status)