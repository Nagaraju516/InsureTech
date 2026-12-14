from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class AuditLog(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    actor_role = models.CharField(max_length=20, default='SYSTEM')
    action = models.CharField(max_length=80, db_index=True)
    entity_type = models.CharField(max_length=80)
    entity_id = models.CharField(max_length=80, blank=True, default='')
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.CharField(max_length=45, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity_type', 'entity_id'], name='idx_audit_entity'),
        ]


class PlatformRating(models.Model):
    class ReviewableType(models.TextChoices):
        PLATFORM = 'PLATFORM', 'Platform Experience'
        PRODUCT = 'PRODUCT', 'Insurance Product'
        CLAIM_EXPERIENCE = 'CLAIM_EXPERIENCE', 'Claim Experience'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='platform_ratings',
    )
    reviewable_type = models.CharField(
        max_length=40,
        choices=ReviewableType.choices,
        default=ReviewableType.PLATFORM,
    )
    reviewable_id = models.PositiveBigIntegerField(default=0)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    feedback = models.TextField(blank=True, default='')
    is_moderated_hidden = models.BooleanField(default=False)
    moderation_reason = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'platform_ratings'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'reviewable_type', 'reviewable_id'],
                name='uq_user_review_item',
            )
        ]
