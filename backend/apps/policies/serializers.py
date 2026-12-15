from datetime import date
from decimal import Decimal
from rest_framework import serializers
from apps.insurance.models import InsuranceProduct
from apps.policies.models import Policy, PolicyHolder


class PolicyHolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyHolder
        fields = [
            'id',
            'full_name',
            'relationship',
            'date_of_birth',
            'nominee_name',
            'nominee_relationship',
            'vehicle_registration',
            'vehicle_type',
            'property_address',
            'property_value',
            'declared_risk_factors',
        ]


class PolicySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    category_code = serializers.CharField(source='product.category.code', read_only=True)
    category_name = serializers.CharField(source='product.category.name', read_only=True)
    customer_name = serializers.SerializerMethodField()
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    policy_holder = PolicyHolderSerializer(read_only=True)
    days_until_expiry = serializers.SerializerMethodField()
    is_expiring_soon = serializers.SerializerMethodField()

    class Meta:
        model = Policy
        fields = [
            'id',
            'policy_number',
            'customer',
            'customer_name',
            'customer_email',
            'product',
            'product_code',
            'product_name',
            'category_code',
            'category_name',
            'policy_holder',
            'coverage_amount',
            'premium_amount',
            'duration_years',
            'coverage_tier',
            'start_date',
            'end_date',
            'days_until_expiry',
            'is_expiring_soon',
            'status',
            'metadata',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'policy_number', 'customer', 'created_at', 'updated_at']

    def get_customer_name(self, obj):
        return obj.customer.user.get_full_name() or obj.customer.user.username

    def get_days_until_expiry(self, obj):
        return (obj.end_date - date.today()).days

    def get_is_expiring_soon(self, obj):
        if obj.status != Policy.Status.ACTIVE:
            return False
        days_left = (obj.end_date - date.today()).days
        return 0 <= days_left <= 30


class PolicyPurchaseSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    coverage_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    duration_years = serializers.IntegerField(min_value=1, max_value=40, default=1)
    coverage_tier = serializers.ChoiceField(
        choices=[('BASIC', 'Basic'), ('STANDARD', 'Standard'), ('COMPREHENSIVE', 'Comprehensive')],
        default='STANDARD',
    )
    # Policy holder / insured details
    holder_full_name = serializers.CharField(max_length=160, required=False, allow_blank=True)
    relationship = serializers.CharField(max_length=60, required=False, default='SELF')
    holder_date_of_birth = serializers.DateField(required=False, allow_null=True)
    nominee_name = serializers.CharField(max_length=160, required=False, allow_blank=True, default='')
    nominee_relationship = serializers.CharField(max_length=60, required=False, allow_blank=True, default='')
    vehicle_registration = serializers.CharField(max_length=40, required=False, allow_blank=True, default='')
    vehicle_type = serializers.CharField(max_length=40, required=False, allow_blank=True, default='')
    property_address = serializers.CharField(max_length=255, required=False, allow_blank=True, default='')
    property_value = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, allow_null=True)
    declared_risk_factors = serializers.JSONField(required=False, default=dict)

    def validate(self, attrs):
        product = (
            InsuranceProduct.objects.select_related('category')
            .filter(pk=attrs['product_id'], is_active=True, category__is_active=True)
            .first()
        )
        if not product:
            raise serializers.ValidationError({'product_id': 'Active insurance product not found.'})

        cov = attrs['coverage_amount']
        if cov < product.min_coverage_amount or cov > product.max_coverage_amount:
            raise serializers.ValidationError(
                {
                    'coverage_amount': (
                        f'Coverage must be between {product.min_coverage_amount} '
                        f'and {product.max_coverage_amount}.'
                    )
                }
            )

        dur = attrs['duration_years']
        if dur < product.min_duration_years or dur > product.max_duration_years:
            raise serializers.ValidationError(
                {
                    'duration_years': (
                        f'Duration must be between {product.min_duration_years} '
                        f'and {product.max_duration_years} years.'
                    )
                }
            )

        # Eligibility age rule check
        rules = product.eligibility_rules or {}
        dob = attrs.get('holder_date_of_birth')
        if not dob:
            request = self.context.get('request')
            customer = getattr(getattr(request, 'user', None), 'customer_profile', None)
            dob = getattr(customer, 'date_of_birth', None)

        if dob:
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            min_age = rules.get('min_age', 18)
            max_age = rules.get('max_age', 85)
            if age < min_age or age > max_age:
                raise serializers.ValidationError(
                    {'holder_date_of_birth': f'Applicant age ({age}) must be between {min_age} and {max_age} for this plan.'}
                )
            attrs['computed_age'] = age
        else:
            attrs['computed_age'] = 30

        cat = product.category.code
        if cat == 'LIFE':
            if not attrs.get('nominee_name', '').strip():
                raise serializers.ValidationError({'nominee_name': 'Nominee name is required for Life Insurance.'})
            if not attrs.get('nominee_relationship', '').strip():
                raise serializers.ValidationError(
                    {'nominee_relationship': 'Nominee relationship is required for Life Insurance.'}
                )
        elif cat == 'VEHICLE':
            if not attrs.get('vehicle_registration', '').strip():
                raise serializers.ValidationError(
                    {'vehicle_registration': 'Vehicle registration number is required for Vehicle Insurance.'}
                )
            if not attrs.get('vehicle_type', '').strip():
                attrs['vehicle_type'] = 'CAR'
        elif cat == 'PROPERTY':
            if not attrs.get('property_address', '').strip():
                raise serializers.ValidationError(
                    {'property_address': 'Property address is required for Property Insurance.'}
                )
            prop_val = attrs.get('property_value')
            if prop_val is None or Decimal(prop_val) <= 0:
                raise serializers.ValidationError(
                    {'property_value': 'Valid property value is required for Property Insurance.'}
                )

        attrs['product'] = product
        return attrs


class PolicyRenewSerializer(serializers.Serializer):
    duration_years = serializers.IntegerField(min_value=1, max_value=30, default=1)


class AdminPolicyUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Policy
        fields = ['status', 'end_date', 'coverage_tier', 'metadata']
