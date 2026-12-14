from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        POLICY = 'POLICY', 'Policy'
        PAYMENT = 'PAYMENT', 'Payment'
        CLAIM = 'CLAIM', 'Claim'
        RENEWAL = 'RENEWAL', 'Renewal'
        ADMIN_ALERT = 'ADMIN_ALERT', 'Admin Alert'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    notification_type = models.CharField(max_length=40, choices=Type.choices, default=Type.POLICY)
    title = models.CharField(max_length=180)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    link_url = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read'], name='idx_notif_user_read'),
        ]

    def __str__(self) -> str:
        return f"[{self.notification_type}] {self.title}"
