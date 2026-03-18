from rest_framework.response import Response

def api_response(toast='false',rowCount=0, msg_type='success', msg="", data=None, errors=None, http_status=200):
    return Response({
        "toast": toast,
        "type": msg_type,
        "message": msg,
        "data": data,
        "rowCount": rowCount,
        "errors": errors
    }, status=http_status)