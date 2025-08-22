from urllib.parse import parse_qs
from channels.auth import AuthMiddlewareStack
from channels.middleware import BaseMiddleware
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import UntypedToken
from django.db import close_old_connections
from django.contrib.auth.models import AnonymousUser
from jwt import decode as jwt_decode
from django.conf import settings

User = get_user_model()

class JwtAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        # scope['query_string'] is bytes
        query_string = scope.get("query_string", b"").decode()
        qs = parse_qs(query_string)
        token = None
        if "token" in qs:
            token = qs["token"][0]
        if token is None:
            scope["user"] = AnonymousUser()
            return await super().__call__(scope, receive, send)
        try:
            UntypedToken(token)  # verifies token signature
            decoded_data = jwt_decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = decoded_data.get("user_id") or decoded_data.get("user_id") or decoded_data.get("sub")
            close_old_connections()
            user = await User.objects.aget(pk=user_id)
            scope["user"] = user
        except Exception as e:
            scope["user"] = AnonymousUser()
        return await super().__call__(scope, receive, send)

def JwtAuthMiddlewareStack(inner):
    return JwtAuthMiddleware(AuthMiddlewareStack(inner))
