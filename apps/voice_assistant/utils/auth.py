class AuthGuard:
    """Placeholder for token validation when integrating with MES auth."""

    def validate(self, token: str | None) -> bool:
        return bool(token)
