from django.db import models
from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory, InsuranceProduct


class PremiumCalculation(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='premium_calculations',
    )
    category = models.ForeignKey(
        InsuranceCategory,
        on_delete=models.PROTECT,
        related_name='premium_calculations',
    )
    product = models.ForeignKey(
        InsuranceProduct,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='premium_calculations',
    )
    input_payload = models.JSONField(default=dict)
    base_premium = models.DecimalField(max_digits=12, decimal_places=2)
    loading_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_rate_percent = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2)
    final_premium = models.DecimalField(max_digits=12, decimal_places=2)
    breakdown = models.JSONField(default=dict)
    is_illustrative = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'premium_calculations'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.category.code} Quote: {self.final_premium}"
