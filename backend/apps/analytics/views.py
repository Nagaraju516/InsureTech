from collections import defaultdict
import csv
from django.db import IntegrityError
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpResponse
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.training.evaluate_models import evaluate_local_models

from apps.accounts.permissions import IsAdminRole
from apps.analytics.models import AuditLog, PlatformRating
from apps.analytics.serializers import (
    AuditLogSerializer,
    PlatformRatingSerializer,
    RatingModerationSerializer,
)
from apps.analytics.services import log_audit_event
from apps.claims.models import Claim
from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory, InsuranceProduct
from apps.intelligence.models import FraudAlert, RiskAssessment
from apps.payments.models import Payment
from apps.policies.models import Policy


def _csv_safe_cell(value) -> str:
    """Neutralize leading spreadsheet formula characters in exported CSV cells."""
    text = '' if value is None else str(value)
    if text and text[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text


class AdminDashboardAnalyticsView(APIView):
    """Database-backed KPIs and chart data for the Administrator Dashboard."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        total_customers = Customer.objects.count()
        total_products = InsuranceProduct.objects.count()
        active_products = InsuranceProduct.objects.filter(is_active=True).count()

        policies_qs = Policy.objects.all()
        total_policies = policies_qs.count()
        active_policies = policies_qs.filter(status=Policy.Status.ACTIVE).count()
        pending_payment_policies = policies_qs.filter(status=Policy.Status.PENDING_PAYMENT).count()
        expired_policies = policies_qs.filter(status=Policy.Status.EXPIRED).count()
        cancelled_policies = policies_qs.filter(status=Policy.Status.CANCELLED).count()

        claims_qs = Claim.objects.all()
        total_claims = claims_qs.count()
        pending_claims = claims_qs.filter(
            status__in=[
                Claim.Status.SUBMITTED,
                Claim.Status.UNDER_REVIEW,
                Claim.Status.ADDITIONAL_INFO,
            ]
        ).count()
        approved_claims = claims_qs.filter(status__in=[Claim.Status.APPROVED, Claim.Status.SETTLED]).count()
        rejected_claims = claims_qs.filter(status=Claim.Status.REJECTED).count()

        payments_qs = Payment.objects.all()
        total_revenue = payments_qs.filter(status=Payment.Status.SUCCESS).aggregate(total=Sum('amount'))['total'] or 0
        success_payments = payments_qs.filter(status=Payment.Status.SUCCESS).count()
        failed_payments = payments_qs.filter(status=Payment.Status.FAILED).count()

        # Category distribution
        category_distribution = []
        for cat in InsuranceCategory.objects.order_by('id'):
            cat_policies = policies_qs.filter(product__category=cat)
            cat_premium = cat_policies.aggregate(total=Sum('premium_amount'))['total'] or 0
            category_distribution.append(
                {
                    'category_code': cat.code,
                    'category_name': cat.name,
                    'policy_count': cat_policies.count(),
                    'active_count': cat_policies.filter(status=Policy.Status.ACTIVE).count(),
                    'premium_volume': float(cat_premium),
                }
            )

        claim_status_distribution = [
            {
                'status': choice_val,
                'count': claims_qs.filter(status=choice_val).count(),
            }
            for choice_val, _ in Claim.Status.choices
        ]

        alerts_qs = FraudAlert.objects.select_related('claim', 'claim__customer__user')
        open_alerts = alerts_qs.filter(status__in=[FraudAlert.Status.OPEN, FraudAlert.Status.ESCALATED])
        high_critical_alerts = open_alerts.filter(
            severity__in=[FraudAlert.Severity.HIGH, FraudAlert.Severity.CRITICAL]
        ).count()
        recent_suspicious_alerts = [
            {
                'id': a.id,
                'claim_id': a.claim_id,
                'claim_reference': a.claim.claim_reference,
                'fraud_score': float(a.fraud_score),
                'severity': a.severity,
                'status': a.status,
                'created_at': a.created_at.isoformat(),
            }
            for a in open_alerts[:6]
        ]

        avg_risk = RiskAssessment.objects.aggregate(avg=Avg('risk_score'))['avg']
        visible_ratings = PlatformRating.objects.filter(is_moderated_hidden=False)
        avg_rating = visible_ratings.aggregate(avg=Avg('rating'))['avg']

        return Response(
            {
                'kpis': {
                    'total_customers': total_customers,
                    'total_products': total_products,
                    'active_products': active_products,
                    'total_policies': total_policies,
                    'active_policies': active_policies,
                    'pending_payment_policies': pending_payment_policies,
                    'expired_policies': expired_policies,
                    'cancelled_policies': cancelled_policies,
                    'total_claims': total_claims,
                    'pending_claims': pending_claims,
                    'approved_claims': approved_claims,
                    'rejected_claims': rejected_claims,
                    'total_payment_volume': float(total_revenue),
                    'successful_payments': success_payments,
                    'failed_payments': failed_payments,
                    'open_fraud_alerts': open_alerts.count(),
                    'high_critical_fraud_alerts': high_critical_alerts,
                    'average_risk_score': round(float(avg_risk), 2) if avg_risk is not None else None,
                    'average_rating': round(float(avg_rating), 2) if avg_rating is not None else None,
                    'total_reviews': visible_ratings.count(),
                },
                'category_distribution': category_distribution,
                'claim_status_distribution': claim_status_distribution,
                'recent_suspicious_alerts': recent_suspicious_alerts,
            }
        )


class AdminReportExportView(APIView):
    """Generates live database reports in JSON or CSV format."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        report_type = request.query_params.get('report_type', 'policies').lower()
        export_format = request.query_params.get('export', 'json').lower()

        if report_type == 'policies':
            headers = ['Policy Number', 'Customer', 'Category', 'Product', 'Coverage', 'Premium', 'Status', 'Start Date', 'End Date']
            rows = [
                [
                    p.policy_number,
                    p.customer.user.username,
                    p.product.category.code,
                    p.product.name,
                    str(p.coverage_amount),
                    str(p.premium_amount),
                    p.status,
                    p.start_date.isoformat(),
                    p.end_date.isoformat(),
                ]
                for p in Policy.objects.select_related('customer__user', 'product__category')
            ]
        elif report_type == 'claims':
            headers = ['Claim Reference', 'Policy Number', 'Customer', 'Title', 'Claim Amount', 'Approved Amount', 'Status', 'Incident Date']
            rows = [
                [
                    c.claim_reference,
                    c.policy.policy_number,
                    c.customer.user.username,
                    c.title,
                    str(c.claim_amount),
                    str(c.approved_amount or ''),
                    c.status,
                    c.incident_date.isoformat(),
                ]
                for c in Claim.objects.select_related('policy', 'customer__user')
            ]
        elif report_type == 'payments':
            headers = ['Transaction Ref', 'Receipt No', 'Policy Number', 'Customer', 'Amount', 'Method', 'Status', 'Paid At']
            rows = [
                [
                    pay.transaction_reference,
                    pay.receipt_number,
                    pay.policy.policy_number,
                    pay.customer.user.username,
                    str(pay.amount),
                    pay.payment_method,
                    pay.status,
                    pay.paid_at.isoformat() if pay.paid_at else '',
                ]
                for pay in Payment.objects.select_related('policy', 'customer__user')
            ]
        elif report_type == 'fraud':
            headers = ['Claim Reference', 'Fraud Score', 'Severity', 'Status', 'Explanation']
            rows = [
                [
                    a.claim.claim_reference,
                    str(a.fraud_score),
                    a.severity,
                    a.status,
                    a.explanation,
                ]
                for a in FraudAlert.objects.select_related('claim')
            ]
        else:
            return Response({'detail': 'Invalid report_type. Choose policies, claims, payments, or fraud.'}, status=400)

        log_audit_event(
            actor=request.user,
            action='ADMIN_REPORT_GENERATED',
            entity_type='Report',
            entity_id=report_type,
            details={'format': export_format, 'row_count': len(rows)},
            request=request,
        )

        if export_format == 'csv':
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="insuretech_{report_type}_report.csv"'
            writer = csv.writer(response)
            writer.writerow([_csv_safe_cell(h) for h in headers])
            writer.writerows([[_csv_safe_cell(cell) for cell in row] for row in rows])
            return response

        return Response({'report_type': report_type, 'headers': headers, 'rows': rows, 'count': len(rows)})


class AdminAuditLogListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = AuditLogSerializer
    search_fields = ['action', 'entity_type', 'entity_id', 'actor__username']
    ordering_fields = ['created_at', 'action']

    def get_queryset(self):
        qs = AuditLog.objects.select_related('actor')
        action = self.request.query_params.get('action')
        if action:
            qs = qs.filter(action__icontains=action.strip())
        entity_type = self.request.query_params.get('entity_type')
        if entity_type:
            qs = qs.filter(entity_type__icontains=entity_type.strip())
        return qs


class PlatformRatingListCreateView(APIView):
    """Genuine 1-10 rating and feedback module with duplicate prevention."""

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get(self, request):
        user = request.user
        is_admin = bool(user and user.is_authenticated and getattr(user, 'is_admin_role', False))
        include_mod = request.query_params.get('include_moderated', '').lower() in ('1', 'true')

        visible_qs = PlatformRating.objects.select_related('user').filter(is_moderated_hidden=False)
        reviewable_type = request.query_params.get('reviewable_type')
        reviewable_id = request.query_params.get('reviewable_id')
        if reviewable_type:
            visible_qs = visible_qs.filter(reviewable_type=reviewable_type.upper())
        if reviewable_id is not None and reviewable_id != '':
            visible_qs = visible_qs.filter(reviewable_id=int(reviewable_id))

        avg_val = visible_qs.aggregate(avg=Avg('rating'))['avg']
        total = visible_qs.count()

        counts_by_score = {
            row['rating']: row['count']
            for row in visible_qs.values('rating').annotate(count=Count('id'))
        }
        distribution = [{'score': score, 'count': counts_by_score.get(score, 0)} for score in range(1, 11)]

        list_qs = PlatformRating.objects.select_related('user')
        if reviewable_type:
            list_qs = list_qs.filter(reviewable_type=reviewable_type.upper())
        if reviewable_id is not None and reviewable_id != '':
            list_qs = list_qs.filter(reviewable_id=int(reviewable_id))
        if not (is_admin and include_mod):
            list_qs = list_qs.filter(is_moderated_hidden=False)

        my_submitted = False
        if user and user.is_authenticated:
            my_submitted = PlatformRating.objects.filter(
                user=user,
                reviewable_type=(reviewable_type or 'PLATFORM').upper(),
                reviewable_id=int(reviewable_id) if (reviewable_id is not None and reviewable_id != '') else 0,
            ).exists()

        return Response(
            {
                'average_rating': round(float(avg_val), 2) if avg_val is not None else None,
                'total_reviews': total,
                'distribution': distribution,
                'my_submitted': my_submitted,
                'reviews': PlatformRatingSerializer(list_qs[:50], many=True).data,
            }
        )

    def post(self, request):
        serializer = PlatformRatingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reviewable_type = serializer.validated_data.get('reviewable_type', PlatformRating.ReviewableType.PLATFORM)
        reviewable_id = serializer.validated_data.get('reviewable_id', 0)

        if PlatformRating.objects.filter(
            user=request.user,
            reviewable_type=reviewable_type,
            reviewable_id=reviewable_id,
        ).exists():
            return Response(
                {'detail': 'You have already submitted a rating for this item.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            rating_obj = serializer.save(user=request.user)
        except IntegrityError:
            return Response(
                {'detail': 'Duplicate rating detected for this reviewable item.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        log_audit_event(
            actor=request.user,
            action='RATING_SUBMITTED',
            entity_type='PlatformRating',
            entity_id=rating_obj.id,
            details={'rating': rating_obj.rating, 'reviewable_type': reviewable_type},
            request=request,
        )
        return Response(PlatformRatingSerializer(rating_obj).data, status=status.HTTP_201_CREATED)


class AdminRatingModerateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def patch(self, request, pk):
        rating_obj = PlatformRating.objects.filter(pk=pk).first()
        if not rating_obj:
            return Response({'detail': 'Rating entry not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RatingModerationSerializer(rating_obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit_event(
            actor=request.user,
            action='RATING_MODERATED',
            entity_type='PlatformRating',
            entity_id=rating_obj.id,
            details={
                'is_moderated_hidden': rating_obj.is_moderated_hidden,
                'moderation_reason': rating_obj.moderation_reason,
            },
            request=request,
        )
        return Response(PlatformRatingSerializer(rating_obj).data)


class AdminAnalyticsTrendsView(APIView):
    """Provides monthly payment/claim trends, fraud severity counts, and local AI model metrics."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        monthly_payments = defaultdict(float)
        for pay in Payment.objects.filter(status=Payment.Status.SUCCESS):
            dt = pay.paid_at or pay.created_at
            monthly_payments[dt.strftime('%Y-%m')] += float(pay.amount)

        monthly_claims = defaultdict(int)
        for clm in Claim.objects.all():
            monthly_claims[clm.created_at.strftime('%Y-%m')] += 1

        severity_breakdown = [
            {'severity': sev_val, 'count': FraudAlert.objects.filter(severity=sev_val).count()}
            for sev_val, _ in FraudAlert.Severity.choices
        ]

        return Response(
            {
                'monthly_payments': [
                    {'month': k, 'volume': round(v, 2)} for k, v in sorted(monthly_payments.items())
                ],
                'monthly_claims': [
                    {'month': k, 'count': v} for k, v in sorted(monthly_claims.items())
                ],
                'fraud_severity_breakdown': severity_breakdown,
                'local_model_metrics': evaluate_local_models(),
            }
        )
