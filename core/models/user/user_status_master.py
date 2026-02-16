from django.db import models


class UserStatusMaster(models.Model):
    """
    Master table for user account statuses.
    Used to control login and lifecycle state of users.
    """

    status_id = models.AutoField(primary_key=True)

    status_code = models.CharField(max_length=50, unique=True)

    status_name = models.CharField(max_length=100)

    description = models.TextField(null=True, blank=True)

    allow_login = models.BooleanField(default=False)

    requires_action = models.BooleanField(default=False)

    sequence = models.IntegerField(default=0)

    is_system_status = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_status_master'
        ordering = ['sequence']

        def __str__(self):
            return f"{self.status_name} ({self.status_code})"