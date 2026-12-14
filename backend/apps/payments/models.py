from django.db import models
from apps.customers.models import Customer
from apps.policies.models import Policy


class Payment(models.Model):
    class Status(models.TextChoices):
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        PENDING = 'PENDING', 'Pending'

    transaction_reference = models.CharField(max_length=64, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='payments',
    )
    policy = models.ForeignKey(
        Policy,
        on_delete=models.CASCADE,
        related_name='payments',
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=40, default='SIMULATED_GATEWAY')
    status = models.CharField(max_length=20, choices=Status.choices, db_index=True)
    failure_reason = models.CharField(max_length=255, blank=True, default='')
    receipt_number = models.CharField(max_length=64, unique=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.transaction_reference} ({self.status})"
