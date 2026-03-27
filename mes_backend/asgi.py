from channels.routing import ProtocolTypeRouter, URLRouter
from core.websocket.routing import websocket_urlpatterns
from core.middleware.token_middleware import TokenAuthMiddlewareStack
from django.core.asgi import get_asgi_application
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mes_backend.settings")

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": TokenAuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})