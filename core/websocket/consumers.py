import json
import hashlib
import logging
import uuid
from datetime import datetime
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger(__name__)

class UserConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        from core.models.websocket_connection import WebSocketConnection
        from core.models.admin.admin_users import AdminUser 
        try:
            logger.info(f"New WebSocket connection attempt")
            
            user = self.scope['user']
            is_authenticated = False

            if user and user.is_authenticated:
                is_authenticated = True
                self.user_id = user.user_id
                self.user_type = 'regular'
                logger.info(f"Regular user authenticated: {self.user_id}")
            else:
                print("here1")
                admin_user = await self._check_admin_user()
                print("here2")
                if admin_user:
                    is_authenticated = True
                    # Handle admin user id safely
                    if hasattr(admin_user, 'id'):
                        self.user_id = admin_user.id
                    elif hasattr(admin_user, 'user_id'):
                        self.user_id = admin_user.user_id
                    elif hasattr(admin_user, 'admin_user_id'):
                        self.user_id = admin_user.admin_user_id
                    else:
                        raise Exception("AdminUser has no valid ID field")
                    self.user_type = 'admin'
                    logger.info(f"Admin user authenticated: {self.user_id}")
            
            if not is_authenticated:
                logger.warning("Connection rejected: Not authenticated")
                await self.close()
                return
            
            self.group_name = f"user_{self.user_id}"
            self.session_id = str(uuid.uuid4())[:8]
            logger.info(f"User {self.user_id} - Session {self.session_id}")
            
            if self.user_type in ['regular', 'admin']:
                await self._force_logout_existing_connections()
                await self._remove_all_connections()
            
            await self._store_connection()
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()
            
            # Send confirmation
            await self.send(text_data=json.dumps({
                "type": "CONNECTED",
                "user_id": self.user_id,
                "user_type": self.user_type,
                "session_id": self.session_id,
                "message": "Connected successfully. All other sessions have been logged out."
            }))
            
            logger.info(f"User {self.user_id} connected. All other connections force logged out.")
            
        except Exception as e:
            logger.error(f"Error in connect: {e}")
            import traceback
            traceback.print_exc()
            await self.close()

    async def disconnect(self, close_code):
        """Handle disconnection"""
        try:
            if hasattr(self, 'channel_name') and hasattr(self, 'user_id'):
                await self._remove_connection()
            
            if hasattr(self, 'group_name'):
                await self.channel_layer.group_discard(self.group_name, self.channel_name)
                
            logger.info(f"User {getattr(self, 'user_id', 'unknown')} disconnected")
            
        except Exception as e:
            logger.error(f"Error in disconnect: {e}")

    async def force_logout(self, event):
        """Handle force logout from another device"""
        try:
            logger.info(f"Force logout triggered for user {self.user_id}")
            
            await self.send(text_data=json.dumps({
                "type": "FORCE_LOGOUT",
                "message": event.get("message", "Logged in from another device"),
                "timestamp": str(datetime.now())
            }))
            
            await self.close()
            
        except Exception as e:
            logger.error(f"Error in force_logout: {e}")

    async def receive(self, text_data):
        """Handle incoming messages"""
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
        """Send force logout to all existing connections"""
        try:
            # Get all active connections for this user
            existing_connections = WebSocketConnection.objects.filter(
                user_id=self.user_id,
                is_active=True
            )
            
            if existing_connections.exists():
                logger.info(f"Found {existing_connections.count()} existing connections to force logout")
                
                # Send force logout to each connection
                from asgiref.sync import async_to_sync
                from channels.layers import get_channel_layer
                channel_layer = get_channel_layer()
                
                for conn in existing_connections:
                    try:
                        async_to_sync(channel_layer.send)(
                            conn.channel_name,
                            {
                                "type": "force_logout",
                                "message": "Logged in from another device",
                                "reason": "new_connection"
                            }
                        )
                        logger.info(f"Force logout sent to {conn.channel_name}")
                    except Exception as e:
                        logger.error(f"Error sending force logout to {conn.channel_name}: {e}")
                        
        except Exception as e:
            logger.error(f"Error in force_logout_existing: {e}")

    @database_sync_to_async
    def _remove_all_connections(self):
        """Remove all existing connections from database"""
        from core.models.websocket_connection import WebSocketConnection
        try:
            deleted_count, _ = WebSocketConnection.objects.filter(
                user_id=self.user_id
            ).delete()
            logger.info(f"Removed {deleted_count} existing connections from database")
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
        """Remove this connection from database"""
        try:
            WebSocketConnection.objects.filter(
                user_id=self.user_id,
                channel_name=self.channel_name
            ).delete()
        except Exception as e:
            logger.error(f"Error removing connection: {e}")
    
    def _get_client_ip(self):
        """Get client IP address"""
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
        from core.models.auth.refresh_token import AuthRefreshToken 

        try:
            query_string = self.scope.get('query_string', b'').decode()

            # 🔥 DEBUG LOG 1
            logger.warning(f"RAW QUERY STRING: {query_string}")

            token = None

            # Extract token
            if 'admin_token=' in query_string:
                token = query_string.split('admin_token=')[1].split('&')[0]

            # 🔥 DEBUG LOG 2
            logger.warning(f"EXTRACTED TOKEN: {token}")

            if not token:
                return None

            # TRY 1: DIRECT MATCH
            refresh_token = AuthRefreshToken.objects.filter(
                token_hash=token,
                is_revoked=False,
                user_type='admin'
            ).first()

            # TRY 2: HASH MATCH
            if not refresh_token:
                hashed_token = hashlib.sha256(token.encode()).hexdigest()

                # 🔥 DEBUG LOG 3
                logger.warning(f"HASHED TOKEN: {hashed_token}")

                refresh_token = AuthRefreshToken.objects.filter(
                    token_hash=hashed_token,
                    is_revoked=False,
                    user_type='admin'
                ).first()

            if not refresh_token:
                logger.warning("Admin token not found or invalid")
                return None

            admin_user = AdminUser.objects.filter(admin_user_id=refresh_token.user_id).first()

            if not admin_user:
                logger.warning("Admin user not found")
                return None

            return admin_user

        except Exception as e:
            logger.error(f"Error checking admin user: {e}")
            return None