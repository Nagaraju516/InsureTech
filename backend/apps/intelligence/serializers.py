from rest_framework import serializers
from apps.intelligence.models import FraudAlert, RiskAssessment


class RiskAssessmentSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    policy_number = serializers.CharField(source='policy.policy_number', read_only=True, default='')

    class Meta:
        model = RiskAssessment
        fields = [
            'id',
            'customer',
            'customer_name',
            'policy',
            'policy_number',
            'category_code',
            'risk_score',
            'risk_category',
            'contributing_factors',
            'explanation',
            'model_version',
            'is_advisory',
            'created_at',
        ]

    def get_customer_name(self, obj):
        return obj.customer.user.get_full_name() or obj.customer.user.username


class RiskEvaluateInputSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    policy_id = serializers.IntegerField(required=False, allow_null=True)
    category_code = serializers.ChoiceField(choices=['HEALTH', 'LIFE', 'VEHICLE', 'PROPERTY'])
    age = serializers.IntegerField(min_value=18, max_value=95, default=32)
    coverage_amount = serializers.FloatField(min_value=1000)
    duration_years = serializers.IntegerField(min_value=1, max_value=40, default=5)
    smoker = serializers.BooleanField(required=False, default=False)
    pre_existing_conditions = serializers.BooleanField(required=False, default=False)
    vehicle_age_years = serializers.IntegerField(min_value=0, max_value=30, required=False, default=2)
    property_age_years = serializers.IntegerField(min_value=0, max_value=100, required=False, default=5)
    fire_protection = serializers.BooleanField(required=False, default=True)
    natural_disaster_zone = serializers.BooleanField(required=False, default=False)
    occupation_risk = serializers.ChoiceField(choices=['LOW', 'MEDIUM', 'HIGH'], required=False, default='LOW')
    declared_risk_factors = serializers.JSONField(required=False, default=dict)


class FraudAlertSerializer(serializers.ModelSerializer):
    claim_reference = serializers.CharField(source='claim.claim_reference', read_only=True)
    claim_amount = serializers.DecimalField(source='claim.claim_amount', max_digits=14, decimal_places=2, read_only=True)
    claim_status = serializers.CharField(source='claim.status', read_only=True)
    policy_number = serializers.CharField(source='claim.policy.policy_number', read_only=True)
    category_code = serializers.CharField(source='claim.policy.product.category.code', read_only=True)
    customer_name = serializers.SerializerMethodField()
    reviewed_by_username = serializers.CharField(source='reviewed_by.username', read_only=True, default='')

    class Meta:
        model = FraudAlert
        fields = [
            'id',
            'claim',
            'claim_reference',
            'claim_amount',
            'claim_status',
            'policy_number',
            'category_code',
            'customer_name',
            'fraud_score',
            'severity',
            'suspicious_indicators',
            'explanation',
            'review_recommendation',
            'status',
            'reviewed_by',
            'reviewed_by_username',
            'resolution_notes',
            'is_advisory',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'claim',
            'fraud_score',
            'severity',
            'suspicious_indicators',
            'explanation',
            'review_recommendation',
            'reviewed_by',
            'is_advisory',
            'created_at',
            'updated_at',
        ]

    def get_customer_name(self, obj):
        return obj.claim.customer.user.get_full_name() or obj.claim.customer.user.username


class FraudAlertUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FraudAlert
        fields = ['status', 'resolution_notes']
