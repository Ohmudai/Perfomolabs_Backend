import json
import hashlib
import logging
import uuid
from datetime import datetime
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger(__name__)

class UserConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        try:
            logger.info("New WebSocket connection attempt")

            user = self.scope.get('user')
            is_authenticated = False

            if user and user.is_authenticated:
                is_authenticated = True
                self.user_id = user.user_id
                self.user_type = 'regular'
            else:
                admin_user = await self._check_admin_user()
                if admin_user:
                    is_authenticated = True
                    self.user_id = admin_user.admin_user_id
                    self.user_type = 'admin'

            if not is_authenticated:
                logger.warning("Connection rejected: Not authenticated")
                await self.close()
                return

            self.group_name = f"user_{self.user_id}"
            self.session_id = str(uuid.uuid4())[:8]

            logger.info(f"User {self.user_id} - Session {self.session_id}")

            await self._force_logout_existing_connections()
            await self._remove_all_connections()
            await self._store_connection()

            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()

            await self.send(text_data=json.dumps({
                "type": "CONNECTED",
                "user_id": self.user_id,
                "user_type": self.user_type,
                "session_id": self.session_id,
                "message": "Connected successfully. All other sessions have been logged out."
            }))

        except Exception as e:
            logger.error(f"Error in connect: {e}")
            await self.close()

    async def disconnect(self, close_code):
        try:
            if hasattr(self, 'channel_name'):
                await self._remove_connection()

            if hasattr(self, 'group_name'):
                await self.channel_layer.group_discard(self.group_name, self.channel_name)

        except Exception as e:
            logger.error(f"Error in disconnect: {e}")

    async def force_logout(self, event):
        try:
            await self.send(text_data=json.dumps({
                "type": "FORCE_LOGOUT",
                "message": event.get("message", "Logged in from another device"),
                "timestamp": str(datetime.now())
            }))
            await self.close()
        except Exception as e:
            logger.error(f"Error in force_logout: {e}")

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)

            if data.get('type') == 'ping':
                await self.send(text_data=json.dumps({
                    "type": "pong",
                    "timestamp": str(datetime.now())
                }))
            else:
                await self.send(text_data=json.dumps({
                    "type": "ECHO",
                    "data": data
                }))

        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                "type": "ERROR",
                "message": "Invalid JSON format"
            }))

    @database_sync_to_async
    def _force_logout_existing_connections(self):
        from core.models.websocket_connection import WebSocketConnection
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer

        try:
            existing_connections = WebSocketConnection.objects.filter(
                user_id=self.user_id,
                is_active=True
            )

            channel_layer = get_channel_layer()

            for conn in existing_connections:
                async_to_sync(channel_layer.send)(
                    conn.channel_name,
                    {
                        "type": "force_logout",
                        "message": "Logged in from another device"
                    }
                )

        except Exception as e:
            logger.error(f"Error in force_logout_existing: {e}")

    @database_sync_to_async
    def _remove_all_connections(self):
        from core.models.websocket_connection import WebSocketConnection

        try:
            WebSocketConnection.objects.filter(
                user_id=self.user_id
            ).delete()
        except Exception as e:
            logger.error(f"Error removing connections: {e}")

    @database_sync_to_async
    def _store_connection(self):
        from core.models.websocket_connection import WebSocketConnection

        try:
            return WebSocketConnection.objects.create(
                user_id=self.user_id,
                channel_name=self.channel_name,
                device_id=self.session_id,
                browser="WebSocket",
                ip_address=self._get_client_ip(),
                user_agent=self._get_user_agent(),
                is_active=True
            )
        except Exception as e:
            logger.error(f"Error storing connection: {e}")
            return None

    @database_sync_to_async
    def _remove_connection(self):
        from core.models.websocket_connection import WebSocketConnection

        try:
            WebSocketConnection.objects.filter(
                user_id=self.user_id,
                channel_name=self.channel_name
            ).delete()
        except Exception as e:
            logger.error(f"Error removing connection: {e}")

    def _get_client_ip(self):
        headers = dict(self.scope.get('headers', []))
        x_forwarded_for = headers.get(b'x-forwarded-for', b'').decode()
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return self.scope.get('client', [None])[0]

    def _get_user_agent(self):
        headers = dict(self.scope.get('headers', []))
        ua = headers.get(b'user-agent', b'')
        return ua.decode()[:200] if ua else ''

    @database_sync_to_async
    def _check_admin_user(self):
        from core.models.admin.admin_users import AdminUser
        from core.models.auth.user_session import UserSession
        from django.utils import timezone
        from rest_framework_simplejwt.tokens import AccessToken

        try:
            query_string = self.scope.get('query_string', b'').decode()
            params = parse_qs(query_string)
            token = params.get('admin_token', [None])[0]

            if not token:
                return None

            try:
                decoded = AccessToken(token)
                admin_user_id = decoded.get("admin_user_id")
            except Exception:
                return None

            hashed_token = hashlib.sha256(token.encode()).hexdigest()

            session = UserSession.objects.filter(
                session_token=hashed_token,
                user_id=admin_user_id,
                is_active=True,
                expires_at__gt=timezone.now()
            ).first()

            if not session:
                return None

            return AdminUser.objects.filter(
                admin_user_id=admin_user_id
            ).first()

        except Exception as e:
            logger.error(f"WebSocket auth error: {str(e)}")
            return None