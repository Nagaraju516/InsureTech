from pathlib import Path
from django.conf import settings
from rest_framework import serializers
from apps.claims.models import Claim, ClaimDocument, ClaimStatusHistory
from apps.policies.models import Policy


def validate_uploaded_claim_file(file_obj):
    if not file_obj:
        raise serializers.ValidationError('A file is required.')
    ext = Path(file_obj.name).suffix.lower()
    if ext not in settings.ALLOWED_CLAIM_DOCUMENT_EXTENSIONS:
        raise serializers.ValidationError(
            f"Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(settings.ALLOWED_CLAIM_DOCUMENT_EXTENSIONS))}."
        )
    if file_obj.size > settings.MAX_CLAIM_DOCUMENT_BYTES:
        max_mb = settings.MAX_CLAIM_DOCUMENT_BYTES // (1024 * 1024)
        raise serializers.ValidationError(f'File exceeds maximum allowed size of {max_mb} MB.')
    content_type = getattr(file_obj, 'content_type', '') or ''
    if content_type and content_type not in settings.ALLOWED_CLAIM_DOCUMENT_MIME_TYPES:
        raise serializers.ValidationError(
            f"Unsupported content type '{content_type}'. Allowed: PDF, PNG, JPG/JPEG."
        )
    return file_obj


class ClaimDocumentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = ClaimDocument
        fields = [
            'id',
            'file_name',
            'content_type',
            'file_size_bytes',
            'download_url',
            'created_at',
        ]

    def get_download_url(self, obj):
        return f'/api/claims/documents/{obj.id}/download/'


class ClaimStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(source='changed_by.username', read_only=True, default='SYSTEM')

    class Meta:
        model = ClaimStatusHistory
        fields = ['id', 'status', 'remarks', 'changed_by_username', 'created_at']


class ClaimSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source='policy.policy_number', read_only=True)
    product_name = serializers.CharField(source='policy.product.name', read_only=True)
    category_code = serializers.CharField(source='policy.product.category.code', read_only=True)
    policy_coverage_amount = serializers.DecimalField(
        source='policy.coverage_amount', max_digits=14, decimal_places=2, read_only=True
    )
    customer_name = serializers.SerializerMethodField()
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    reviewed_by_username = serializers.CharField(source='reviewed_by.username', read_only=True, default='')
    documents = ClaimDocumentSerializer(many=True, read_only=True)
    status_history = ClaimStatusHistorySerializer(many=True, read_only=True)
    latest_fraud_alert = serializers.SerializerMethodField()

    class Meta:
        model = Claim
        fields = [
            'id',
            'claim_reference',
            'customer',
            'customer_name',
            'customer_email',
            'policy',
            'policy_number',
            'product_name',
            'category_code',
            'policy_coverage_amount',
            'claim_amount',
            'approved_amount',
            'incident_date',
            'title',
            'description',
            'status',
            'admin_remarks',
            'reviewed_by',
            'reviewed_by_username',
            'reviewed_at',
            'documents',
            'status_history',
            'latest_fraud_alert',
            'created_at',
            'updated_at',
        ]

    def get_customer_name(self, obj):
        return obj.customer.user.get_full_name() or obj.customer.user.username

    def get_latest_fraud_alert(self, obj):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if not (user and user.is_authenticated and getattr(user, 'is_admin_role', False)):
            return None
        alert = obj.fraud_alerts.first()
        if not alert:
            return None
        return {
            'id': alert.id,
            'fraud_score': str(alert.fraud_score),
            'severity': alert.severity,
            'status': alert.status,
            'suspicious_indicators': alert.suspicious_indicators,
            'explanation': alert.explanation,
            'review_recommendation': alert.review_recommendation,
        }


class ClaimSubmitSerializer(serializers.Serializer):
    policy_id = serializers.IntegerField()
    claim_amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=1)
    incident_date = serializers.DateField()
    title = serializers.CharField(max_length=180)
    description = serializers.CharField(min_length=10)

    def validate(self, attrs):
        request = self.context['request']
        customer = getattr(request.user, 'customer_profile', None)
        policy = (
            Policy.objects.select_related('product__category')
            .filter(pk=attrs['policy_id'], customer=customer)
            .first()
        )
        if not policy:
            raise serializers.ValidationError({'policy_id': 'Policy not found for your account.'})
        if policy.status != Policy.Status.ACTIVE:
            raise serializers.ValidationError(
                {'policy_id': f'Claims can only be submitted against ACTIVE policies (current: {policy.status}).'}
            )
        attrs['policy'] = policy
        return attrs


class AdminClaimReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            Claim.Status.UNDER_REVIEW,
            Claim.Status.ADDITIONAL_INFO,
            Claim.Status.APPROVED,
            Claim.Status.REJECTED,
            Claim.Status.SETTLED,
        ]
    )
    admin_remarks = serializers.CharField(required=False, allow_blank=True, default='')
    approved_amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, min_value=0, required=False, allow_null=True
    )

    def validate(self, attrs):
        status_val = attrs['status']
        remarks = (attrs.get('admin_remarks') or '').strip()
        if status_val in (Claim.Status.APPROVED, Claim.Status.REJECTED, Claim.Status.ADDITIONAL_INFO) and not remarks:
            raise serializers.ValidationError(
                {'admin_remarks': f'Remarks/reason are required when setting status to {status_val}.'}
            )
        return attrs
