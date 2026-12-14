from rest_framework import serializers
from apps.insurance.models import InsuranceCategory, InsuranceProduct
from apps.premiums.models import PremiumCalculation


class PremiumCalculateInputSerializer(serializers.Serializer):
    category_code = serializers.ChoiceField(choices=InsuranceCategory.Code.choices)
    product_id = serializers.IntegerField(required=False, allow_null=True)
    coverage_amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=1000)
    duration_years = serializers.IntegerField(min_value=1, max_value=40, default=1)
    customer_age = serializers.IntegerField(min_value=18, max_value=95, default=30)
    coverage_tier = serializers.ChoiceField(
        choices=[('BASIC', 'Basic'), ('STANDARD', 'Standard'), ('COMPREHENSIVE', 'Comprehensive')],
        default='STANDARD',
    )
    # Category-specific optional inputs
    family_members_count = serializers.IntegerField(min_value=1, max_value=10, required=False, default=1)
    pre_existing_conditions = serializers.BooleanField(required=False, default=False)
    smoker = serializers.BooleanField(required=False, default=False)
    occupation_risk = serializers.ChoiceField(
        choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High')],
        required=False,
        default='LOW',
    )
    critical_illness_rider = serializers.BooleanField(required=False, default=False)
    vehicle_type = serializers.ChoiceField(
        choices=[('CAR', 'Car'), ('TWO_WHEELER', 'Two-Wheeler'), ('COMMERCIAL', 'Commercial')],
        required=False,
        default='CAR',
    )
    vehicle_age_years = serializers.IntegerField(min_value=0, max_value=30, required=False, default=2)
    coverage_type = serializers.ChoiceField(
        choices=[('COMPREHENSIVE', 'Comprehensive'), ('THIRD_PARTY', 'Third-Party')],
        required=False,
        default='COMPREHENSIVE',
    )
    no_claim_bonus_years = serializers.IntegerField(min_value=0, max_value=10, required=False, default=0)
    property_type = serializers.ChoiceField(
        choices=[('APARTMENT', 'Apartment'), ('INDEPENDENT_HOUSE', 'Independent House'), ('COMMERCIAL', 'Commercial')],
        required=False,
        default='APARTMENT',
    )
    property_value = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, allow_null=True)
    building_age_years = serializers.IntegerField(min_value=0, max_value=100, required=False, default=5)
    fire_protection = serializers.BooleanField(required=False, default=True)
    natural_disaster_zone = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        product_id = attrs.get('product_id')
        if product_id:
            product = InsuranceProduct.objects.select_related('category').filter(pk=product_id, is_active=True).first()
            if not product:
                raise serializers.ValidationError({'product_id': 'Selected active insurance product not found.'})
            if product.category.code != attrs['category_code']:
                raise serializers.ValidationError(
                    {'product_id': f'Product belongs to {product.category.code}, not {attrs["category_code"]}.'}
                )
            attrs['product'] = product
        return attrs


class PremiumCalculationSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source='category.code', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True, default='')

    class Meta:
        model = PremiumCalculation
        fields = [
            'id',
            'category_code',
            'product',
            'product_name',
            'input_payload',
            'base_premium',
            'loading_amount',
            'discount_amount',
            'tax_rate_percent',
            'tax_amount',
            'final_premium',
            'breakdown',
            'is_illustrative',
            'created_at',
        ]
