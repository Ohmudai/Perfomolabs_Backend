from __future__ import annotations

import httpx

from utils.config import CONFIG


class MESAPIClient:
    """Optional live MES API client (read-only)."""

    def post_form(self, endpoint: str, form_data: dict | None = None, auth_token: str | None = None) -> dict:
        url = f"{CONFIG.mes_api_base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        headers = {}
        token = auth_token or CONFIG.mes_auth_token
        if token:
            headers["Authorization"] = f"Bearer {token}"

        with httpx.Client(timeout=CONFIG.mes_api_timeout_sec) as client:
            response = client.post(url, data=form_data or {}, headers=headers)
            response.raise_for_status()
            return response.json()
