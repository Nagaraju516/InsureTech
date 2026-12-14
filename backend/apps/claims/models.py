from django.conf import settings
from django.db import models
from apps.customers.models import Customer
from apps.policies.models import Policy


class Claim(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'Submitted', 'Submitted'
        UNDER_REVIEW = 'Under Review', 'Under Review'
        ADDITIONAL_INFO = 'Additional Information Required', 'Additional Information Required'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'
        SETTLED = 'Settled', 'Settled'

    claim_reference = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='claims',
    )
    policy = models.ForeignKey(
        Policy,
        on_delete=models.CASCADE,
        related_name='claims',
    )
    claim_amount = models.DecimalField(max_digits=14, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    incident_date = models.DateField()
    title = models.CharField(max_length=180)
    description = models.TextField()
    status = models.CharField(
        max_length=40,
        choices=Status.choices,
        default=Status.SUBMITTED,
        db_index=True,
    )
    admin_remarks = models.TextField(blank=True, default='')
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_claims',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'claims'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.claim_reference} ({self.status})"


class ClaimDocument(models.Model):
    claim = models.ForeignKey(
        Claim,
        on_delete=models.CASCADE,
        related_name='documents',
    )
    file_name = models.CharField(max_length=255)
    file = models.FileField(upload_to='claim_documents/%Y/%m/')
    content_type = models.CharField(max_length=100)
    file_size_bytes = models.BigIntegerField()
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='uploaded_claim_documents',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'claim_documents'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.file_name} ({self.claim.claim_reference})"


class ClaimStatusHistory(models.Model):
    """Immutable timeline log for every claim status transition."""

    claim = models.ForeignKey(
        Claim,
        on_delete=models.CASCADE,
        related_name='status_history',
    )
    status = models.CharField(max_length=40, choices=Claim.Status.choices)
    remarks = models.TextField(blank=True, default='')
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='claim_status_changes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'claim_status_history'
        ordering = ['created_at']

    def __str__(self) -> str:
        return f"{self.claim.claim_reference} -> {self.status}"
