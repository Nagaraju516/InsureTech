from django.db import models


class InsuranceCategory(models.Model):
    class Code(models.TextChoices):
        HEALTH = 'HEALTH', 'Health Insurance'
        LIFE = 'LIFE', 'Life Insurance'
        VEHICLE = 'VEHICLE', 'Vehicle Insurance'
        PROPERTY = 'PROPERTY', 'Property Insurance'

    code = models.CharField(max_length=30, choices=Code.choices, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    eligibility_summary = models.TextField()
    claim_requirements_summary = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'insurance_categories'
        ordering = ['id']
        verbose_name_plural = 'Insurance Categories'

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class InsuranceProduct(models.Model):
    category = models.ForeignKey(
        InsuranceCategory,
        on_delete=models.PROTECT,
        related_name='products',
    )
    product_code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=160)
    sub_type = models.CharField(max_length=80)
    summary = models.TextField()
    coverage_details = models.JSONField(default=list)
    exclusions = models.JSONField(default=list)
    eligibility_rules = models.JSONField(default=dict)
    min_coverage_amount = models.DecimalField(max_digits=14, decimal_places=2)
    max_coverage_amount = models.DecimalField(max_digits=14, decimal_places=2)
    base_rate_percent = models.DecimalField(max_digits=6, decimal_places=4)
    min_duration_years = models.PositiveIntegerField(default=1)
    max_duration_years = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'insurance_products'
        ordering = ['category__id', 'id']

    def __str__(self) -> str:
        return f"{self.product_code} - {self.name}"
