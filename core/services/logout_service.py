import hashlib
from datetime import datetime, timezone as dt_timezone

from rest_framework_simplejwt.tokens import AccessToken

from core.models.auth.jwt_blacklist import JWTBlacklist


class LogoutService:

    @staticmethod
    def logout(token):
        try:
            access_token = AccessToken(token)

            # 1️⃣ Hash the JWT (same reason as refresh tokens)
            token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()

            # 2️⃣ Convert exp -> datetime
            exp_timestamp = access_token["exp"]
            expires_at = datetime.fromtimestamp(
                exp_timestamp,
                tz=dt_timezone.utc
            )
           
            # 3️⃣ Store hashed token
            JWTBlacklist.objects.create(
                token=token_hash,
                expires_at=expires_at
            )

            return True, None

        except Exception as e:
            # Optional: log e for debugging
            return None, "Invalid or expired token"