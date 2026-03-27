# utils/auth.py
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.db import close_old_connections
from django.contrib.auth.models import AnonymousUser

User = get_user_model()

async def get_user_from_token(token):

    from channels.db import database_sync_to_async

    @database_sync_to_async
    def fetch_user(user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return AnonymousUser()

    try:
        # Validate the token (raises exception if invalid)
        untoken = UntypedToken(token)
        user_id = untoken['user_id']
        close_old_connections()
        return await fetch_user(user_id)
    except (InvalidToken, TokenError, KeyError):
        return AnonymousUser()