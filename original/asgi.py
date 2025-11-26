import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import stock.routing
import order.routing
import accounts.routing

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "original.settings")
django.setup()

application = ProtocolTypeRouter({
    "http": get_asgi_application(),  # 普通の HTTP
    "websocket": AuthMiddlewareStack(
        URLRouter(
            stock.routing.websocket_urlpatterns +
            order.routing.websocket_urlpatterns +
            accounts.routing.websocket_urlpatterns
        )
    ),
})
