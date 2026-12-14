from datetime import timedelta
import secrets
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import PasswordResetToken
from apps.accounts.serializers import (
    ChangePasswordSerializer,
    CustomerRegisterSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UserSummarySerializer,
)
from apps.analytics.services import log_audit_event
from apps.customers.models import Customer
from apps.notifications.services import create_notification

User = get_user_model()


def _build_token_response(user):
    refresh = RefreshToken.for_user(user)
    refresh['role'] = user.role
    refresh['username'] = user.username
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserSummarySerializer(user).data,
    }


class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        payload = {'status': 'ok', 'service': 'insuretech-backend'}
        if request.query_params.get('deep', '').lower() in ('1', 'true'):
            from django.db import connection

            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
                cursor.fetchone()
            payload['database'] = 'connected'
        return Response(payload)


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        serializer = CustomerRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            role=User.Role.CUSTOMER,
        )
        Customer.objects.create(
            user=user,
            phone=data.get('phone', ''),
            date_of_birth=data.get('date_of_birth'),
            address_line1=data.get('address_line1', ''),
            city=data.get('city', ''),
            state=data.get('state', ''),
            postal_code=data.get('postal_code', ''),
        )
        create_notification(
            user=user,
            notification_type='POLICY',
            title='Welcome to InsureTech',
            message='Your customer account is active. Explore Health, Life, Vehicle, and Property plans.',
            link_url='/policies',
        )
        log_audit_event(
            actor=user,
            action='CUSTOMER_REGISTERED',
            entity_type='User',
            entity_id=user.id,
            details={'username': user.username},
            request=request,
        )
        return Response(_build_token_response(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        log_audit_event(
            actor=user,
            action='USER_LOGIN',
            entity_type='User',
            entity_id=user.id,
            details={'role': user.role},
            request=request,
        )
        return Response(_build_token_response(user), status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit_event(
            actor=request.user,
            action='USER_LOGOUT',
            entity_type='User',
            entity_id=request.user.id,
            request=request,
        )
        return Response({'detail': 'Logged out successfully.'}, status=status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)


class SessionInfoView(APIView):
    """Returns authenticated session summary including active policy and unread alert counts."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        unread_count = user.notifications.filter(is_read=False).count()
        active_policies = 0
        customer = getattr(user, 'customer_profile', None)
        if customer:
            active_policies = customer.policies.filter(status='ACTIVE').count()
        return Response(
            {
                'user': UserSummarySerializer(user).data,
                'unread_notifications': unread_count,
                'active_policies': active_policies,
            }
        )


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['current_password']):
            return Response(
                {'current_password': ['Current password is incorrect.']},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password', 'updated_at'])
        log_audit_event(
            actor=user,
            action='PASSWORD_CHANGED',
            entity_type='User',
            entity_id=user.id,
            request=request,
        )
        return Response({'detail': 'Password updated successfully.'})


class PasswordResetRequestView(APIView):
    """Local demonstration workflow: issues a short-lived local reset token without external SMTP."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email'].strip().lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        demo_token = None
        if user:
            PasswordResetToken.objects.filter(user=user, is_used=False).update(is_used=True)
            demo_token = secrets.token_urlsafe(24)
            PasswordResetToken.objects.create(
                user=user,
                token=demo_token,
                expires_at=timezone.now() + timedelta(minutes=30),
            )
            log_audit_event(
                actor=user,
                action='PASSWORD_RESET_REQUESTED',
                entity_type='User',
                entity_id=user.id,
                request=request,
            )
        return Response(
            {
                'detail': 'If an account matches that email, a local demonstration reset token has been generated.',
                'local_demo_mode': True,
                'demo_reset_token': demo_token,
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_value = serializer.validated_data['token'].strip()
        reset_obj = PasswordResetToken.objects.select_related('user').filter(token=token_value).first()
        if not reset_obj or not reset_obj.is_valid():
            return Response(
                {'detail': 'Invalid or expired reset token.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = reset_obj.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password', 'updated_at'])
        reset_obj.is_used = True
        reset_obj.save(update_fields=['is_used'])
        log_audit_event(
            actor=user,
            action='PASSWORD_RESET_COMPLETED',
            entity_type='User',
            entity_id=user.id,
            request=request,
        )
        return Response({'detail': 'Password has been reset successfully. You may now log in.'})
