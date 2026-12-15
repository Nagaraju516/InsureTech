from datetime import date, timedelta
from decimal import Decimal
import secrets
from django.db import transaction
from django.db.models import Count, Sum
from django.http import FileResponse
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsCustomerOwnerOrAdmin, IsCustomerRole
from apps.analytics.services import log_audit_event
from apps.customers.models import Customer
from apps.notifications.services import create_notification
from apps.payments.models import Payment
from apps.payments.serializers import PaymentSerializer, SimulatePaymentSerializer
from apps.policies.models import Policy
from apps.policies.pdf_utils import build_payment_receipt_pdf


def _add_years(d: date, years: int) -> date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:
        return d + timedelta(days=365 * years)


class SimulatePaymentView(APIView):
    """Cash-free simulated payment gateway for policy activation and renewal."""

    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    @transaction.atomic
    def post(self, request):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        serializer = SimulatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        policy = (
            Policy.objects.select_related('product', 'product__category')
            .filter(pk=data['policy_id'], customer=customer)
            .first()
        )
        if not policy:
            return Response({'detail': 'Policy not found.'}, status=status.HTTP_404_NOT_FOUND)
        if policy.status == Policy.Status.CANCELLED:
            return Response({'detail': 'Cannot pay for a cancelled policy.'}, status=status.HTTP_400_BAD_REQUEST)

        metadata = dict(policy.metadata or {})
        pending_renewal = metadata.get('pending_renewal')
        purpose = data['purpose']
        if purpose == 'AUTO':
            purpose = 'RENEWAL' if (pending_renewal and policy.status != Policy.Status.PENDING_PAYMENT) else 'INITIAL'

        if purpose == 'RENEWAL' and pending_renewal:
            amount = Decimal(str(pending_renewal['renewal_premium']))
            renewal_years = int(pending_renewal['duration_years'])
        else:
            if policy.status == Policy.Status.ACTIVE and not pending_renewal:
                return Response(
                    {'detail': 'This policy is already active. Initiate a renewal before paying again.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            amount = policy.premium_amount
            renewal_years = 0

        tx_ref = f"TXN-{timezone.now().strftime('%Y%m%d')}-{secrets.token_hex(4).upper()}"
        rcpt_no = f"RCP-{timezone.now().strftime('%Y%m%d')}-{secrets.token_hex(4).upper()}"

        if data['simulate_outcome'] in ('FAILURE', 'FAILED'):
            reason = data['failure_reason'].strip() or 'Simulated gateway decline for demonstration testing.'
            payment = Payment.objects.create(
                transaction_reference=tx_ref,
                receipt_number=rcpt_no,
                customer=customer,
                policy=policy,
                amount=amount,
                payment_method=data['payment_method'],
                status=Payment.Status.FAILED,
                failure_reason=reason,
            )
            create_notification(
                user=request.user,
                notification_type='PAYMENT',
                title=f'Simulated Payment Failed ({tx_ref})',
                message=f'Payment of ₹{amount} for policy {policy.policy_number} failed: {reason}',
                link_url='/payments',
            )
            log_audit_event(
                actor=request.user,
                action='PAYMENT_SIMULATION_FAILED',
                entity_type='Payment',
                entity_id=payment.id,
                details={'transaction_reference': tx_ref, 'policy_number': policy.policy_number},
                request=request,
            )
            return Response(PaymentSerializer(payment).data, status=status.HTTP_402_PAYMENT_REQUIRED)

        payment = Payment.objects.create(
            transaction_reference=tx_ref,
            receipt_number=rcpt_no,
            customer=customer,
            policy=policy,
            amount=amount,
            payment_method=data['payment_method'],
            status=Payment.Status.SUCCESS,
            paid_at=timezone.now(),
        )

        if purpose == 'RENEWAL' and renewal_years > 0:
            base_date = max(policy.end_date, date.today())
            policy.end_date = _add_years(base_date, renewal_years)
            policy.duration_years += renewal_years
            policy.premium_amount = amount
            policy.status = Policy.Status.ACTIVE
            metadata.pop('pending_renewal', None)
            policy.metadata = metadata
            policy.save(
                update_fields=['end_date', 'duration_years', 'premium_amount', 'status', 'metadata', 'updated_at']
            )
        else:
            policy.status = Policy.Status.ACTIVE
            policy.save(update_fields=['status', 'updated_at'])

        create_notification(
            user=request.user,
            notification_type='PAYMENT',
            title=f'Payment Confirmed ({rcpt_no})',
            message=(
                f'Cash-free simulated payment of ₹{amount} succeeded for policy '
                f'{policy.policy_number}. Your coverage is ACTIVE.'
            ),
            link_url='/payments',
        )
        log_audit_event(
            actor=request.user,
            action='PAYMENT_SIMULATION_SUCCESS',
            entity_type='Payment',
            entity_id=payment.id,
            details={
                'transaction_reference': tx_ref,
                'receipt_number': rcpt_no,
                'policy_number': policy.policy_number,
                'amount': str(amount),
            },
            request=request,
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class MyPaymentListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    serializer_class = PaymentSerializer

    def get_queryset(self):
        customer, _ = Customer.objects.get_or_create(user=self.request.user)
        qs = Payment.objects.filter(customer=customer).select_related(
            'policy', 'policy__product', 'policy__product__category', 'customer__user'
        )
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        return qs


class PaymentReceiptDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerOwnerOrAdmin]
    serializer_class = PaymentSerializer
    queryset = Payment.objects.select_related(
        'policy', 'policy__product', 'policy__product__category', 'customer__user'
    )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        data = self.get_serializer(instance).data
        note = 'Cash-free simulated demonstration receipt. No real monetary charge occurred.'
        data['receipt_disclaimer'] = note
        data['receipt'] = {
            'receipt_number': instance.receipt_number,
            'transaction_reference': instance.transaction_reference,
            'customer_name': data.get('customer_name'),
            'customer_email': data.get('customer_email'),
            'policy_number': data.get('policy_number'),
            'product_name': data.get('product_name'),
            'category': data.get('category_code'),
            'amount': str(instance.amount),
            'currency': 'INR',
            'payment_method': instance.payment_method,
            'status': instance.status,
            'paid_at': instance.paid_at.isoformat() if instance.paid_at else None,
            'note': note,
        }
        return Response(data)


class PaymentListView(generics.ListAPIView):
    """Role-aware payment list: returns all payments for ADMIN, own payments for CUSTOMER."""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PaymentSerializer
    search_fields = ['transaction_reference', 'receipt_number', 'policy__policy_number', 'customer__user__username']
    ordering_fields = ['created_at', 'amount', 'status']

    def get_queryset(self):
        qs = Payment.objects.select_related(
            'policy', 'policy__product', 'policy__product__category', 'customer__user'
        )
        if not getattr(self.request.user, 'is_admin_role', False):
            customer, _ = Customer.objects.get_or_create(user=self.request.user)
            qs = qs.filter(customer=customer)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        return qs


class AdminPaymentListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = PaymentSerializer
    search_fields = ['transaction_reference', 'receipt_number', 'policy__policy_number', 'customer__user__username']
    ordering_fields = ['created_at', 'amount', 'status']

    def get_queryset(self):
        qs = Payment.objects.select_related(
            'policy', 'policy__product', 'policy__product__category', 'customer__user'
        )
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        return qs


class PaymentReceiptPdfView(APIView):
    """Downloadable PDF simulated payment receipt (owner or admin only)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        payment = Payment.objects.select_related(
            'policy', 'policy__product', 'customer__user'
        ).filter(pk=pk).first()
        if not payment:
            return Response({'detail': 'Payment record not found.'}, status=status.HTTP_404_NOT_FOUND)
        is_admin = getattr(request.user, 'is_admin_role', False)
        if not (is_admin or payment.customer.user_id == request.user.id):
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        pdf_buffer = build_payment_receipt_pdf(payment)
        return FileResponse(
            pdf_buffer,
            as_attachment=True,
            filename=f'{payment.receipt_number}.pdf',
            content_type='application/pdf',
        )


class AdminPaymentSummaryView(APIView):
    """Returns simulated payment totals, success rate, and method breakdown for admins."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        total = Payment.objects.count()
        success_qs = Payment.objects.filter(status=Payment.Status.SUCCESS)
        success_count = success_qs.count()
        failed_count = Payment.objects.filter(status=Payment.Status.FAILED).count()
        volume = success_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        by_method = list(
            Payment.objects.values('payment_method')
            .annotate(count=Count('id'), volume=Sum('amount'))
            .order_by('-count')
        )
        return Response(
            {
                'total_transactions': total,
                'successful_transactions': success_count,
                'failed_transactions': failed_count,
                'success_rate_percent': round((success_count / total) * 100, 2) if total else 0.0,
                'total_successful_volume': str(volume),
                'by_method': [
                    {
                        'payment_method': row['payment_method'],
                        'count': row['count'],
                        'volume': str(row['volume'] or Decimal('0.00')),
                    }
                    for row in by_method
                ],
            }
        )
