from django.db import models
from django.utils import timezone

class WebSocketConnection(models.Model):
    # Connection details
    user_id = models.IntegerField(db_index=True)
    channel_name = models.CharField(max_length=191, unique=True)
    device_id = models.CharField(max_length=50, db_index=True)
    
    # Client information
    browser = models.CharField(max_length=50, blank=True, null=True)
    ip_address = models.CharField(max_length=50, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    
    # Timestamps
    connected_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)

    session_id = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'websocket_connections'
        ordering = ['-connected_at']
        indexes = [
            models.Index(fields=['user_id']),
            models.Index(fields=['device_id']),
            models.Index(fields=['user_id', 'is_active']),
            models.Index(fields=['connected_at']),
        ]
        verbose_name = 'WebSocket Connection'
        verbose_name_plural = 'WebSocket Connections'

    def __str__(self):
        return f"User {self.user_id} - {self.device_id} - {self.browser}"

    @classmethod
    def get_active_connections(cls, user_id):
        """Get all active connections for a user"""
        return cls.objects.filter(user_id=user_id, is_active=True)

    @classmethod
    def get_connection_count(cls, user_id):
        """Get count of active connections for a user"""
        return cls.objects.filter(user_id=user_id, is_active=True).count()

    @classmethod
    def remove_oldest_connection(cls, user_id):
        """Remove oldest connection for a user"""
        oldest = cls.objects.filter(
            user_id=user_id, 
            is_active=True
        ).order_by('connected_at').first()
        
        if oldest:
            oldest.delete()
            return oldest
        return None

    def mark_inactive(self):
        """Mark this connection as inactive"""
        self.is_active = False
        self.save(update_fields=['is_active'])