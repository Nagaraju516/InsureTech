from django.db import models
from apps.customers.models import Customer
from apps.insurance.models import InsuranceProduct


class PolicyHolder(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='policy_holders',
    )
    full_name = models.CharField(max_length=160)
    relationship = models.CharField(max_length=60, default='SELF')
    date_of_birth = models.DateField(null=True, blank=True)
    nominee_name = models.CharField(max_length=160, blank=True, default='')
    nominee_relationship = models.CharField(max_length=60, blank=True, default='')
    vehicle_registration = models.CharField(max_length=40, blank=True, default='')
    vehicle_type = models.CharField(max_length=40, blank=True, default='')
    property_address = models.CharField(max_length=255, blank=True, default='')
    property_value = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    declared_risk_factors = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'policy_holders'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.full_name} ({self.relationship})"


class Policy(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = 'PENDING_PAYMENT', 'Pending Payment'
        ACTIVE = 'ACTIVE', 'Active'
        EXPIRED = 'EXPIRED', 'Expired'
        CANCELLED = 'CANCELLED', 'Cancelled'

    policy_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='policies',
    )
    product = models.ForeignKey(
        InsuranceProduct,
        on_delete=models.PROTECT,
        related_name='policies',
    )
    policy_holder = models.ForeignKey(
        PolicyHolder,
        on_delete=models.PROTECT,
        related_name='policies',
    )
    coverage_amount = models.DecimalField(max_digits=14, decimal_places=2)
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2)
    duration_years = models.PositiveIntegerField(default=1)
    coverage_tier = models.CharField(max_length=40, default='STANDARD')
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING_PAYMENT,
        db_index=True,
    )
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'policies'
        ordering = ['-created_at']
        verbose_name_plural = 'Policies'

    def __str__(self) -> str:
        return f"{self.policy_number} ({self.status})"
