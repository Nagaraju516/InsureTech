from rest_framework import serializers
from apps.analytics.models import AuditLog, PlatformRating


class AuditLogSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source='actor.username', read_only=True, default='SYSTEM')

    class Meta:
        model = AuditLog
        fields = [
            'id',
            'actor',
            'actor_username',
            'actor_role',
            'action',
            'entity_type',
            'entity_id',
            'details',
            'ip_address',
            'created_at',
        ]


class PlatformRatingSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    user_full_name = serializers.SerializerMethodField()

    class Meta:
        model = PlatformRating
        fields = [
            'id',
            'user',
            'username',
            'user_full_name',
            'reviewable_type',
            'reviewable_id',
            'rating',
            'feedback',
            'is_moderated_hidden',
            'moderation_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user', 'is_moderated_hidden', 'moderation_reason', 'created_at', 'updated_at']

    def get_user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    def validate_feedback(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) < 5:
            raise serializers.ValidationError('Please share at least 5 characters of genuine feedback.')
        return cleaned


class RatingModerationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformRating
        fields = ['is_moderated_hidden', 'moderation_reason']
