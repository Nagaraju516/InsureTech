from rest_framework import serializers
from apps.payments.models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source='policy.policy_number', read_only=True)
    product_name = serializers.CharField(source='policy.product.name', read_only=True)
    category_code = serializers.CharField(source='policy.product.category.code', read_only=True)
    customer_name = serializers.SerializerMethodField()
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id',
            'transaction_reference',
            'receipt_number',
            'customer',
            'customer_name',
            'customer_email',
            'policy',
            'policy_number',
            'product_name',
            'category_code',
            'amount',
            'payment_method',
            'status',
            'failure_reason',
            'paid_at',
            'created_at',
        ]

    def get_customer_name(self, obj):
        return obj.customer.user.get_full_name() or obj.customer.user.username


class SimulatePaymentSerializer(serializers.Serializer):
    policy_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(
        choices=[
            ('SIMULATED_GATEWAY', 'Simulated Gateway'),
            ('SIMULATED_UPI', 'Simulated UPI'),
            ('SIMULATED_NETBANKING', 'Simulated NetBanking'),
            ('SIMULATED_WALLET', 'Simulated Wallet'),
        ],
        default='SIMULATED_GATEWAY',
    )
    simulate_outcome = serializers.ChoiceField(
        choices=[('SUCCESS', 'Success'), ('FAILURE', 'Failure'), ('FAILED', 'Failed')],
        default='SUCCESS',
    )

    def validate_simulate_outcome(self, value):
        return 'FAILURE' if value == 'FAILED' else value
    purpose = serializers.ChoiceField(
        choices=[('AUTO', 'Auto'), ('INITIAL', 'Initial Purchase'), ('RENEWAL', 'Renewal')],
        default='AUTO',
    )
    failure_reason = serializers.CharField(max_length=255, required=False, allow_blank=True, default='')

    def validate(self, attrs):
        raw = self.initial_data if isinstance(self.initial_data, dict) else {}
        forbidden_fields = {'card_number', 'cvv', 'cvc', 'card_pin', 'expiry_date'}
        if forbidden_fields.intersection(set(raw.keys())):
            raise serializers.ValidationError(
                'Real card details are never accepted or stored. Use the cash-free simulated payment options.'
            )
        return attrs
