from urllib.parse import parse_qs
from channels.db import database_sync_to_async
from django.conf import settings
# from jwt import decode as jwt_decode, InvalidTokenError
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from core.models.user.users import User

class SimpleAnonymousUser:
    id = None
    user_id = None
    is_active = False
    deleted_at = None
    
    @property
    def is_authenticated(self):
        return False
    
    @property
    def is_anonymous(self):
        return True
    
    def get_username(self):
        return ''
    
    def __str__(self):
        return 'AnonymousUser'


@database_sync_to_async
def get_user_from_token(token: str):
    try:
        access_token = AccessToken(token)
        user_id = access_token.get("user_id")

        print("USER ID FROM TOKEN:", user_id)

        if not user_id:
            return SimpleAnonymousUser()

        try:
            user = User.objects.get(user_id=user_id, deleted_at__isnull=True)

            if not user.is_active:
                return SimpleAnonymousUser()

            return user

        except User.DoesNotExist:
            print("User not found")
            return SimpleAnonymousUser()

    except TokenError as e:
        print("Token Error:", e)
        return SimpleAnonymousUser()
    except Exception as e:
        print("Unexpected Error:", e)
        print("JWT ERROR:", str(e))
        return SimpleAnonymousUser()

class TokenAuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        query_string = scope.get("query_string", b"").decode()
        params = parse_qs(query_string)
        token = params.get("token", [None])[0]

        if token:
            scope["user"] = await get_user_from_token(token)
        else:
            scope["user"] = SimpleAnonymousUser()

        return await self.app(scope, receive, send)


def TokenAuthMiddlewareStack(inner):
    from channels.sessions import SessionMiddlewareStack
    return SessionMiddlewareStack(TokenAuthMiddleware(inner))