from django.db.models import Count, Sum
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsCustomerRole
from apps.analytics.services import log_audit_event
from apps.claims.models import Claim
from apps.customers.models import Customer
from apps.customers.serializers import AdminCustomerSerializer, CustomerProfileSerializer
from apps.notifications.models import Notification
from apps.payments.models import Payment
from apps.policies.models import Policy


class CustomerMeProfileView(APIView):
    """Customer self-service profile get & update."""

    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    def _get_or_create_profile(self, user):
        profile, _ = Customer.objects.get_or_create(user=user)
        return profile

    def get(self, request):
        profile = self._get_or_create_profile(request.user)
        return Response(CustomerProfileSerializer(profile).data)

    def patch(self, request):
        profile = self._get_or_create_profile(request.user)
        serializer = CustomerProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit_event(
            actor=request.user,
            action='CUSTOMER_PROFILE_UPDATED',
            entity_type='Customer',
            entity_id=profile.id,
            request=request,
        )
        return Response(serializer.data)


class CustomerDashboardView(APIView):
    """Aggregated customer dashboard backed by live database queries."""

    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    def get(self, request):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        policies = Policy.objects.filter(customer=customer).select_related('product', 'product__category')
        claims = Claim.objects.filter(customer=customer).select_related('policy')
        payments = Payment.objects.filter(customer=customer)

        total_paid = (
            payments.filter(status=Payment.Status.SUCCESS).aggregate(total=Sum('amount'))['total'] or 0
        )
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()

        recent_policies = [
            {
                'id': p.id,
                'policy_number': p.policy_number,
                'product_name': p.product.name,
                'category': p.product.category.code,
                'coverage_amount': str(p.coverage_amount),
                'premium_amount': str(p.premium_amount),
                'status': p.status,
                'end_date': p.end_date.isoformat(),
            }
            for p in policies[:5]
        ]

        recent_claims = [
            {
                'id': c.id,
                'claim_reference': c.claim_reference,
                'policy_number': c.policy.policy_number,
                'title': c.title,
                'claim_amount': str(c.claim_amount),
                'status': c.status,
                'created_at': c.created_at.isoformat(),
            }
            for c in claims[:5]
        ]

        coverage_by_category = [
            {
                'category': row['product__category__code'],
                'total_coverage': float(row['total_cov'] or 0),
                'count': row['cnt'],
            }
            for row in policies.filter(status=Policy.Status.ACTIVE)
            .values('product__category__code')
            .annotate(total_cov=Sum('coverage_amount'), cnt=Count('id'))
        ]

        return Response(
            {
                'profile': CustomerProfileSerializer(customer).data,
                'stats': {
                    'total_policies': policies.count(),
                    'active_policies': policies.filter(status=Policy.Status.ACTIVE).count(),
                    'pending_payment_policies': policies.filter(status=Policy.Status.PENDING_PAYMENT).count(),
                    'expired_policies': policies.filter(status=Policy.Status.EXPIRED).count(),
                    'total_claims': claims.count(),
                    'pending_claims': claims.filter(
                        status__in=[
                            Claim.Status.SUBMITTED,
                            Claim.Status.UNDER_REVIEW,
                            Claim.Status.ADDITIONAL_INFO,
                        ]
                    ).count(),
                    'approved_or_settled_claims': claims.filter(
                        status__in=[Claim.Status.APPROVED, Claim.Status.SETTLED]
                    ).count(),
                    'total_paid': str(total_paid),
                    'unread_notifications': unread_notifications,
                },
                'coverage_by_category': coverage_by_category,
                'recent_policies': recent_policies,
                'recent_claims': recent_claims,
            },
            status=status.HTTP_200_OK,
        )


class AdminCustomerListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = AdminCustomerSerializer
    search_fields = ['user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone', 'city']
    ordering_fields = ['created_at', 'user__username']

    def get_queryset(self):
        qs = (
            Customer.objects.select_related('user')
            .annotate(
                policies_count=Count('policies', distinct=True),
                claims_count=Count('claims', distinct=True),
            )
            .order_by('-created_at')
        )
        is_active_param = self.request.query_params.get('is_active')
        if is_active_param is not None and is_active_param != '':
            qs = qs.filter(user__is_active=(is_active_param.lower() in ('1', 'true')))
        city = self.request.query_params.get('city', '').strip()
        if city:
            qs = qs.filter(city__icontains=city)
        return qs


class AdminCustomerDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = AdminCustomerSerializer

    def get_queryset(self):
        return Customer.objects.select_related('user').annotate(
            policies_count=Count('policies', distinct=True),
            claims_count=Count('claims', distinct=True),
        )

    def perform_update(self, serializer):
        customer = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action='ADMIN_CUSTOMER_UPDATED',
            entity_type='Customer',
            entity_id=customer.id,
            details={'is_active': customer.user.is_active},
            request=self.request,
        )
