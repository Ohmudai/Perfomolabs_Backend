from django.db import models


class NotificationLog(models.Model):

    NOTIFICATION_TYPES = [
        ("REMINDER_7", "7 Day Reminder"),
        ("WARNING_3", "3 Day Warning"),
        ("WARNING_1", "1 Day Warning"),
        ("EXPIRED", "Expired"),
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SENT", "Sent"),
        ("FAILED", "Failed"),
    ]

    subscription_cycle = models.ForeignKey(
    "core.SubscriptionCycle",
    on_delete=models.CASCADE,
    related_name="notification_logs",
    null=True,
    blank=True
    )

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subscription_cycle", "notification_type"],
                name="unique_notification_per_cycle_type"
            )
        ]

    def __str__(self):
        return f"{self.subscription_cycle_id} - {self.notification_type}"