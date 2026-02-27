import time
import logging


logger = logging.getLogger("request_logger")


class RequestLoggingMiddleware:
    """
    Logs request path, method, response status, and response time.
    Does NOT log request body, passwords, or tokens.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.monotonic()

        response = self.get_response(request)

        duration_ms = round((time.monotonic() - start_time) * 1000, 2)

        logger.info(
            "%s %s %s %sms",
            request.method,
            request.path,
            response.status_code,
            duration_ms
        )

        return response