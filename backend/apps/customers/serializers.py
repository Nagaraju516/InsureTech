from datetime import date
from rest_framework import serializers
from apps.customers.models import Customer


class CustomerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    is_active = serializers.BooleanField(source='user.is_active', read_only=True)
    age = serializers.IntegerField(read_only=True)
    profile_completeness = serializers.SerializerMethodField()
    missing_fields = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_active',
            'phone',
            'date_of_birth',
            'age',
            'address_line1',
            'address_line2',
            'city',
            'state',
            'postal_code',
            'country',
            'occupation',
            'emergency_contact',
            'profile_completeness',
            'missing_fields',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def _compute_missing_fields(self, obj):
        tracked = [
            'phone',
            'date_of_birth',
            'address_line1',
            'city',
            'state',
            'postal_code',
            'occupation',
            'emergency_contact',
        ]
        return [field for field in tracked if not getattr(obj, field, None)]

    def get_profile_completeness(self, obj):
        missing = self._compute_missing_fields(obj)
        completed = 8 - len(missing)
        return round((completed / 8) * 100)

    def get_missing_fields(self, obj):
        return self._compute_missing_fields(obj)

    def validate_date_of_birth(self, value):
        if value and value >= date.today():
            raise serializers.ValidationError('Date of birth must be in the past.')
        return value

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        if user_data:
            user = instance.user
            for attr in ('first_name', 'last_name'):
                if attr in user_data:
                    setattr(user, attr, user_data[attr])
            user.save(update_fields=['first_name', 'last_name', 'updated_at'])
        return super().update(instance, validated_data)


class AdminCustomerSerializer(CustomerProfileSerializer):
    is_active = serializers.BooleanField(source='user.is_active')
    policies_count = serializers.IntegerField(read_only=True, default=0)
    claims_count = serializers.IntegerField(read_only=True, default=0)

    class Meta(CustomerProfileSerializer.Meta):
        fields = CustomerProfileSerializer.Meta.fields + ['policies_count', 'claims_count']

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        if user_data:
            user = instance.user
            updated = []
            for attr in ('first_name', 'last_name', 'is_active'):
                if attr in user_data:
                    setattr(user, attr, user_data[attr])
                    updated.append(attr)
            if updated:
                updated.append('updated_at')
                user.save(update_fields=updated)
        return super(CustomerProfileSerializer, self).update(instance, validated_data)
