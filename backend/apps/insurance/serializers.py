from rest_framework import serializers
from apps.insurance.models import InsuranceCategory, InsuranceProduct


class InsuranceCategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True, default=0)
    min_base_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, read_only=True, default=None, allow_null=True
    )
    max_coverage_limit = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True, default=None, allow_null=True
    )

    class Meta:
        model = InsuranceCategory
        fields = [
            'id',
            'code',
            'name',
            'description',
            'eligibility_summary',
            'claim_requirements_summary',
            'is_active',
            'product_count',
            'min_base_rate_percent',
            'max_coverage_limit',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InsuranceProductSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source='category.code', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    eligibility_summary = serializers.CharField(source='category.eligibility_summary', read_only=True)
    claim_requirements_summary = serializers.CharField(
        source='category.claim_requirements_summary',
        read_only=True,
    )

    class Meta:
        model = InsuranceProduct
        fields = [
            'id',
            'category',
            'category_code',
            'category_name',
            'product_code',
            'name',
            'sub_type',
            'summary',
            'coverage_details',
            'exclusions',
            'eligibility_rules',
            'eligibility_summary',
            'claim_requirements_summary',
            'min_coverage_amount',
            'max_coverage_amount',
            'base_rate_percent',
            'min_duration_years',
            'max_duration_years',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        min_cov = attrs.get('min_coverage_amount', getattr(self.instance, 'min_coverage_amount', None))
        max_cov = attrs.get('max_coverage_amount', getattr(self.instance, 'max_coverage_amount', None))
        if min_cov is not None and max_cov is not None and min_cov > max_cov:
            raise serializers.ValidationError(
                {'max_coverage_amount': 'Maximum coverage must be greater than or equal to minimum coverage.'}
            )
        min_dur = attrs.get('min_duration_years', getattr(self.instance, 'min_duration_years', 1))
        max_dur = attrs.get('max_duration_years', getattr(self.instance, 'max_duration_years', 30))
        if min_dur > max_dur:
            raise serializers.ValidationError(
                {'max_duration_years': 'Maximum duration must be greater than or equal to minimum duration.'}
            )
        rate = attrs.get('base_rate_percent', getattr(self.instance, 'base_rate_percent', None))
        if rate is not None and rate <= 0:
            raise serializers.ValidationError({'base_rate_percent': 'Base rate percent must be positive.'})
        return attrs
