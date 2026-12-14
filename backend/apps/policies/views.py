from datetime import date, timedelta
import csv
import secrets
from django.db import transaction
from django.http import FileResponse, HttpResponse
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsCustomerOwnerOrAdmin, IsCustomerRole
from apps.analytics.services import log_audit_event
from apps.customers.models import Customer
from apps.notifications.services import create_notification
from apps.policies.models import Policy, PolicyHolder
from apps.policies.pdf_utils import build_policy_certificate_pdf
from apps.policies.serializers import (
    AdminPolicyUpdateSerializer,
    PolicyPurchaseSerializer,
    PolicyRenewSerializer,
    PolicySerializer,
)
from apps.policies.services import process_policy_renewals_and_expiries
from apps.premiums.services import calculate_illustrative_premium


def _add_years(start: date, years: int) -> date:
    try:
        return start.replace(year=start.year + years)
    except ValueError:
        # Handle Feb 29
        return start + timedelta(days=365 * years)


def _generate_policy_number() -> str:
    return f"POL-{date.today().year}-{secrets.token_hex(3).upper()}"


class MyPolicyListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    serializer_class = PolicySerializer

    def get_queryset(self):
        customer, _ = Customer.objects.get_or_create(user=self.request.user)
        qs = Policy.objects.filter(customer=customer).select_related(
            'product', 'product__category', 'policy_holder', 'customer__user'
        )
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(product__category__code__iexact=category.strip())
        return qs


class PolicyPurchaseView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    @transaction.atomic
    def post(self, request):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        serializer = PolicyPurchaseSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        product = data['product']
        declared_risk = data.get('declared_risk_factors') or {}
        if data.get('vehicle_type'):
            declared_risk.setdefault('vehicle_type', data['vehicle_type'])
        if data.get('property_value'):
            declared_risk.setdefault('property_value', str(data['property_value']))

        prem = calculate_illustrative_premium(
            category_code=product.category.code,
            coverage_amount=data['coverage_amount'],
            duration_years=data['duration_years'],
            customer_age=data['computed_age'],
            coverage_tier=data['coverage_tier'],
            base_rate_percent=product.base_rate_percent,
            extras=declared_risk,
        )

        holder_name = (data.get('holder_full_name') or '').strip() or (
            request.user.get_full_name() or request.user.username
        )
        holder = PolicyHolder.objects.create(
            customer=customer,
            full_name=holder_name,
            relationship=data.get('relationship', 'SELF'),
            date_of_birth=data.get('holder_date_of_birth') or customer.date_of_birth,
            nominee_name=data.get('nominee_name', ''),
            nominee_relationship=data.get('nominee_relationship', ''),
            vehicle_registration=data.get('vehicle_registration', ''),
            vehicle_type=data.get('vehicle_type', ''),
            property_address=data.get('property_address', ''),
            property_value=data.get('property_value'),
            declared_risk_factors=declared_risk,
        )

        start = date.today()
        end = _add_years(start, data['duration_years'])
        policy = Policy.objects.create(
            policy_number=_generate_policy_number(),
            customer=customer,
            product=product,
            policy_holder=holder,
            coverage_amount=data['coverage_amount'],
            premium_amount=prem['final_premium'],
            duration_years=data['duration_years'],
            coverage_tier=data['coverage_tier'],
            start_date=start,
            end_date=end,
            status=Policy.Status.PENDING_PAYMENT,
            metadata={
                'premium_breakdown': prem['breakdown'],
                'applicant_age': data['computed_age'],
            },
        )

        # Trigger local advisory Risk Assessment
        from apps.intelligence.services import run_and_store_risk_assessment

        risk_record = run_and_store_risk_assessment(
            customer=customer,
            policy=policy,
            category_code=product.category.code,
            age=data['computed_age'],
            coverage_amount=float(policy.coverage_amount),
            duration_years=policy.duration_years,
            declared_risk_factors=declared_risk,
        )

        create_notification(
            user=request.user,
            notification_type='POLICY',
            title=f'Policy {policy.policy_number} Created',
            message=(
                f'Your {product.name} policy has been created (Status: Pending Payment). '
                f'Complete the simulated payment of ₹{policy.premium_amount} to activate coverage.'
            ),
            link_url='/my-policies',
        )
        log_audit_event(
            actor=request.user,
            action='POLICY_CREATED',
            entity_type='Policy',
            entity_id=policy.id,
            details={
                'policy_number': policy.policy_number,
                'product_code': product.product_code,
                'risk_score': str(risk_record.risk_score),
            },
            request=request,
        )

        response_data = PolicySerializer(policy).data
        response_data['advisory_risk_assessment'] = {
            'id': risk_record.id,
            'risk_score': str(risk_record.risk_score),
            'risk_category': risk_record.risk_category,
            'explanation': risk_record.explanation,
        }
        return Response(response_data, status=status.HTTP_201_CREATED)


class PolicyDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerOwnerOrAdmin]
    serializer_class = PolicySerializer
    queryset = Policy.objects.select_related(
        'product', 'product__category', 'policy_holder', 'customer__user'
    )


class PolicyRenewView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    @transaction.atomic
    def post(self, request, pk):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        policy = Policy.objects.select_related('product__category', 'policy_holder').filter(
            pk=pk, customer=customer
        ).first()
        if not policy:
            return Response({'detail': 'Policy not found.'}, status=status.HTTP_404_NOT_FOUND)
        if policy.status == Policy.Status.CANCELLED:
            return Response(
                {'detail': 'Cancelled policies cannot be renewed.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PolicyRenewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        years = serializer.validated_data['duration_years']

        age = customer.age or 30
        prem = calculate_illustrative_premium(
            category_code=policy.product.category.code,
            coverage_amount=policy.coverage_amount,
            duration_years=years,
            customer_age=age,
            coverage_tier=policy.coverage_tier,
            base_rate_percent=policy.product.base_rate_percent,
            extras=policy.policy_holder.declared_risk_factors or {},
        )

        metadata = dict(policy.metadata or {})
        metadata['pending_renewal'] = {
            'duration_years': years,
            'renewal_premium': str(prem['final_premium']),
            'requested_on': date.today().isoformat(),
        }
        policy.metadata = metadata
        policy.save(update_fields=['metadata', 'updated_at'])

        create_notification(
            user=request.user,
            notification_type='RENEWAL',
            title=f'Renewal Quote Ready for {policy.policy_number}',
            message=(
                f'Complete your simulated renewal payment of ₹{prem["final_premium"]} '
                f'to extend coverage by {years} year(s).'
            ),
            link_url='/my-policies',
        )
        log_audit_event(
            actor=request.user,
            action='POLICY_RENEWAL_INITIATED',
            entity_type='Policy',
            entity_id=policy.id,
            details={'duration_years': years, 'renewal_premium': str(prem['final_premium'])},
            request=request,
        )
        return Response(
            {
                'policy': PolicySerializer(policy).data,
                'renewal_quote': {
                    'duration_years': years,
                    'amount': str(prem['final_premium']),
                    'breakdown': prem['breakdown'],
                },
            }
        )


class PolicyListView(generics.ListAPIView):
    """Role-aware policy list: returns all policies for ADMIN, own policies for CUSTOMER."""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PolicySerializer
    search_fields = ['policy_number', 'customer__user__username', 'customer__user__email', 'product__name']
    ordering_fields = ['created_at', 'end_date', 'coverage_amount', 'premium_amount']

    def get_queryset(self):
        qs = Policy.objects.select_related('product', 'product__category', 'policy_holder', 'customer__user')
        if not getattr(self.request.user, 'is_admin_role', False):
            customer, _ = Customer.objects.get_or_create(user=self.request.user)
            qs = qs.filter(customer=customer)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(product__category__code__iexact=category.strip())
        return qs


class AdminPolicyListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = PolicySerializer
    search_fields = ['policy_number', 'customer__user__username', 'customer__user__email', 'product__name']
    ordering_fields = ['created_at', 'end_date', 'coverage_amount', 'premium_amount']

    def get_queryset(self):
        qs = Policy.objects.select_related('product', 'product__category', 'policy_holder', 'customer__user')
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(product__category__code__iexact=category.strip())
        return qs


class AdminPolicyDetailUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    queryset = Policy.objects.select_related('product', 'product__category', 'policy_holder', 'customer__user')

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return AdminPolicyUpdateSerializer
        return PolicySerializer

    def perform_update(self, serializer):
        policy = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action='ADMIN_POLICY_UPDATED',
            entity_type='Policy',
            entity_id=policy.id,
            details={'policy_number': policy.policy_number, 'status': policy.status},
            request=self.request,
        )


class PolicyCertificatePdfView(APIView):
    """Downloadable PDF policy certificate (owner or admin only)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        policy = Policy.objects.select_related(
            'product', 'product__category', 'policy_holder', 'customer__user'
        ).filter(pk=pk).first()
        if not policy:
            return Response({'detail': 'Policy not found.'}, status=status.HTTP_404_NOT_FOUND)
        is_admin = getattr(request.user, 'is_admin_role', False)
        if not (is_admin or policy.customer.user_id == request.user.id):
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        pdf_buffer = build_policy_certificate_pdf(policy)
        return FileResponse(
            pdf_buffer,
            as_attachment=True,
            filename=f'{policy.policy_number}_certificate.pdf',
            content_type='application/pdf',
        )


class PolicyCancelView(APIView):
    """Allows customers to cancel PENDING_PAYMENT policies or admins to cancel any non-cancelled policy."""

    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        policy = Policy.objects.select_related('customer__user').filter(pk=pk).first()
        if not policy:
            return Response({'detail': 'Policy not found.'}, status=status.HTTP_404_NOT_FOUND)

        is_admin = getattr(request.user, 'is_admin_role', False)
        is_owner = policy.customer.user_id == request.user.id
        if not (is_admin or is_owner):
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        if not is_admin and policy.status != Policy.Status.PENDING_PAYMENT:
            return Response(
                {'detail': 'Customers can only cancel policies that are PENDING_PAYMENT.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if policy.status == Policy.Status.CANCELLED:
            return Response({'detail': 'Policy is already cancelled.'}, status=status.HTTP_400_BAD_REQUEST)

        reason = (request.data.get('reason') or 'Cancelled by user request').strip()
        policy.status = Policy.Status.CANCELLED
        meta = dict(policy.metadata or {})
        meta['cancellation_reason'] = reason
        policy.metadata = meta
        policy.save(update_fields=['status', 'metadata', 'updated_at'])

        create_notification(
            user=policy.customer.user,
            notification_type='POLICY',
            title=f'Policy {policy.policy_number} Cancelled',
            message=f'Policy {policy.policy_number} has been cancelled. Reason: {reason}',
            link_url='/my-policies',
        )
        log_audit_event(
            actor=request.user,
            action='POLICY_CANCELLED',
            entity_type='Policy',
            entity_id=policy.id,
            details={'policy_number': policy.policy_number, 'reason': reason},
            request=request,
        )
        return Response(PolicySerializer(policy).data)


class AdminRenewalExpirySweepView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request):
        window_days = int(request.data.get('window_days', 30))
        summary = process_policy_renewals_and_expiries(actor=request.user, reminder_window_days=window_days)
        return Response(summary)


class AdminPolicyExportCsvView(APIView):
    """Exports filtered policies directly as a CSV attachment for administrators."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        qs = Policy.objects.select_related('customer__user', 'product__category').order_by('-created_at')
        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="insuretech_policies_export.csv"'
        writer = csv.writer(response)
        writer.writerow(['Policy Number', 'Customer', 'Category', 'Product', 'Coverage', 'Premium', 'Status', 'Start Date', 'End Date'])
        for p in qs:
            writer.writerow([
                p.policy_number,
                p.customer.user.username,
                p.product.category.code,
                p.product.name,
                str(p.coverage_amount),
                str(p.premium_amount),
                p.status,
                p.start_date.isoformat(),
                p.end_date.isoformat(),
            ])
        return response
