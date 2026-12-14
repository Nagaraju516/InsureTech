from datetime import date
from pathlib import Path
import secrets
from django.db import transaction
from django.http import FileResponse
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsCustomerOwnerOrAdmin, IsCustomerRole
from apps.analytics.services import log_audit_event
from apps.claims.models import Claim, ClaimDocument, ClaimStatusHistory
from apps.claims.serializers import (
    AdminClaimReviewSerializer,
    ClaimDocumentSerializer,
    ClaimSerializer,
    ClaimStatusHistorySerializer,
    ClaimSubmitSerializer,
    validate_uploaded_claim_file,
)
from apps.customers.models import Customer
from apps.intelligence.services import evaluate_and_store_fraud_alert
from apps.notifications.services import create_notification


def _generate_claim_reference() -> str:
    return f"CLM-{date.today().year}-{secrets.token_hex(3).upper()}"


def _store_claim_document(claim: Claim, uploaded_file, user) -> ClaimDocument:
    validate_uploaded_claim_file(uploaded_file)
    safe_name = Path(uploaded_file.name).name[:255]
    return ClaimDocument.objects.create(
        claim=claim,
        file_name=safe_name,
        file=uploaded_file,
        content_type=(getattr(uploaded_file, 'content_type', '') or 'application/octet-stream')[:100],
        file_size_bytes=uploaded_file.size,
        uploaded_by=user,
    )


class MyClaimListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    serializer_class = ClaimSerializer

    def get_queryset(self):
        customer, _ = Customer.objects.get_or_create(user=self.request.user)
        qs = (
            Claim.objects.filter(customer=customer)
            .select_related('policy', 'policy__product', 'policy__product__category', 'customer__user', 'reviewed_by')
            .prefetch_related('documents')
        )
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class ClaimSubmitView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @transaction.atomic
    def post(self, request):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        serializer = ClaimSubmitSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        files = request.FILES.getlist('documents') or request.FILES.getlist('document')
        for f in files:
            validate_uploaded_claim_file(f)

        claim = Claim.objects.create(
            claim_reference=_generate_claim_reference(),
            customer=customer,
            policy=data['policy'],
            claim_amount=data['claim_amount'],
            incident_date=data['incident_date'],
            title=data['title'].strip(),
            description=data['description'].strip(),
            status=Claim.Status.SUBMITTED,
        )
        ClaimStatusHistory.objects.create(
            claim=claim,
            status=Claim.Status.SUBMITTED,
            remarks='Claim submitted by customer.',
            changed_by=request.user,
        )

        for f in files:
            _store_claim_document(claim, f, request.user)

        # Run local advisory fraud evaluation
        evaluate_and_store_fraud_alert(claim)

        create_notification(
            user=request.user,
            notification_type='CLAIM',
            title=f'Claim {claim.claim_reference} Submitted',
            message=(
                f'Your claim for policy {claim.policy.policy_number} (₹{claim.claim_amount}) '
                f'has been received and is awaiting review.'
            ),
            link_url='/claims',
        )
        log_audit_event(
            actor=request.user,
            action='CLAIM_SUBMITTED',
            entity_type='Claim',
            entity_id=claim.id,
            details={'claim_reference': claim.claim_reference, 'claim_amount': str(claim.claim_amount)},
            request=request,
        )
        return Response(ClaimSerializer(claim, context={'request': request}).data, status=status.HTTP_201_CREATED)


class ClaimDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerOwnerOrAdmin]
    serializer_class = ClaimSerializer
    queryset = (
        Claim.objects.select_related(
            'policy', 'policy__product', 'policy__product__category', 'customer__user', 'reviewed_by'
        )
        .prefetch_related('documents', 'fraud_alerts')
    )


class ClaimDocumentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, pk):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        claim = Claim.objects.filter(pk=pk, customer=customer).first()
        if not claim:
            return Response({'detail': 'Claim not found.'}, status=status.HTTP_404_NOT_FOUND)
        if claim.status in (Claim.Status.REJECTED, Claim.Status.SETTLED):
            return Response(
                {'detail': f'Cannot upload documents to a {claim.status} claim.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        uploaded = request.FILES.get('file') or request.FILES.get('document')
        doc = _store_claim_document(claim, uploaded, request.user)
        log_audit_event(
            actor=request.user,
            action='CLAIM_DOCUMENT_UPLOADED',
            entity_type='ClaimDocument',
            entity_id=doc.id,
            details={'claim_reference': claim.claim_reference, 'file_name': doc.file_name},
            request=request,
        )
        return Response(ClaimDocumentSerializer(doc).data, status=status.HTTP_201_CREATED)


class ClaimDocumentDownloadView(APIView):
    """Restricted download endpoint accessible strictly to owning customer or Admin."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, doc_id):
        doc = ClaimDocument.objects.select_related('claim__customer__user').filter(pk=doc_id).first()
        if not doc:
            return Response({'detail': 'Document not found.'}, status=status.HTTP_404_NOT_FOUND)

        is_admin = getattr(request.user, 'is_admin_role', False)
        is_owner = doc.claim.customer.user_id == request.user.id
        if not (is_admin or is_owner):
            return Response(
                {'detail': 'You do not have permission to access this document.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not doc.file:
            return Response({'detail': 'File payload missing.'}, status=status.HTTP_404_NOT_FOUND)

        return FileResponse(
            doc.file.open('rb'),
            as_attachment=True,
            filename=Path(doc.file_name).name,
            content_type=doc.content_type or 'application/octet-stream',
        )


class ClaimListView(generics.ListAPIView):
    """Role-aware claim list: returns all claims for ADMIN, own claims for CUSTOMER."""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ClaimSerializer
    search_fields = ['claim_reference', 'title', 'policy__policy_number', 'customer__user__username']
    ordering_fields = ['created_at', 'claim_amount', 'status', 'incident_date']

    def get_queryset(self):
        qs = (
            Claim.objects.select_related(
                'policy', 'policy__product', 'policy__product__category', 'customer__user', 'reviewed_by'
            )
            .prefetch_related('documents', 'fraud_alerts')
        )
        if not getattr(self.request.user, 'is_admin_role', False):
            customer = getattr(self.request.user, 'customer_profile', None)
            if not customer:
                return Claim.objects.none()
            qs = qs.filter(customer=customer)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(policy__product__category__code__iexact=category.strip())
        return qs


class AdminClaimListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = ClaimSerializer
    search_fields = ['claim_reference', 'title', 'policy__policy_number', 'customer__user__username']
    ordering_fields = ['created_at', 'claim_amount', 'status', 'incident_date']

    def get_queryset(self):
        qs = (
            Claim.objects.select_related(
                'policy', 'policy__product', 'policy__product__category', 'customer__user', 'reviewed_by'
            )
            .prefetch_related('documents', 'fraud_alerts')
        )
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(policy__product__category__code__iexact=category.strip())
        return qs


class AdminClaimReviewView(APIView):
    """Human administrator decision endpoint. AI alerts never auto-decide claims."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    @transaction.atomic
    def post(self, request, pk):
        claim = Claim.objects.select_related('policy', 'customer__user').filter(pk=pk).first()
        if not claim:
            return Response({'detail': 'Claim not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AdminClaimReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        new_status = data['status']
        approved_amount = data.get('approved_amount')
        if new_status in (Claim.Status.APPROVED, Claim.Status.SETTLED):
            if approved_amount is None:
                approved_amount = min(claim.claim_amount, claim.policy.coverage_amount)
            elif approved_amount > claim.policy.coverage_amount:
                return Response(
                    {'approved_amount': ['Approved amount cannot exceed policy coverage amount.']},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            claim.approved_amount = approved_amount
        elif new_status == Claim.Status.REJECTED:
            claim.approved_amount = 0

        claim.status = new_status
        claim.admin_remarks = (data.get('admin_remarks') or '').strip()
        claim.reviewed_by = request.user
        claim.reviewed_at = timezone.now()
        claim.save()
        ClaimStatusHistory.objects.create(
            claim=claim,
            status=new_status,
            remarks=claim.admin_remarks,
            changed_by=request.user,
        )

        create_notification(
            user=claim.customer.user,
            notification_type='CLAIM',
            title=f'Claim {claim.claim_reference}: {claim.status}',
            message=(
                f'Your claim {claim.claim_reference} status is now "{claim.status}". '
                + (f'Remarks: {claim.admin_remarks}' if claim.admin_remarks else '')
            ),
            link_url='/claims',
        )
        log_audit_event(
            actor=request.user,
            action='ADMIN_CLAIM_REVIEWED',
            entity_type='Claim',
            entity_id=claim.id,
            details={
                'claim_reference': claim.claim_reference,
                'status': claim.status,
                'approved_amount': str(claim.approved_amount) if claim.approved_amount is not None else None,
            },
            request=request,
        )
        return Response(ClaimSerializer(claim, context={'request': request}).data)

    def patch(self, request, pk):
        return self.post(request, pk)


class ClaimTimelineView(APIView):
    """Returns immutable timestamped transition history for a claim (owner or admin)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        claim = Claim.objects.select_related('customer__user').filter(pk=pk).first()
        if not claim:
            return Response({'detail': 'Claim not found.'}, status=status.HTTP_404_NOT_FOUND)
        is_admin = getattr(request.user, 'is_admin_role', False)
        if not (is_admin or claim.customer.user_id == request.user.id):
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        history = claim.status_history.select_related('changed_by').all()
        return Response(
            {
                'claim_reference': claim.claim_reference,
                'current_status': claim.status,
                'timeline': ClaimStatusHistorySerializer(history, many=True).data,
            }
        )


class ClaimWithdrawView(APIView):
    """Allows customers to withdraw a Submitted claim before review begins."""

    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]

    @transaction.atomic
    def post(self, request, pk):
        customer, _ = Customer.objects.get_or_create(user=request.user)
        claim = Claim.objects.filter(pk=pk, customer=customer).first()
        if not claim:
            return Response({'detail': 'Claim not found.'}, status=status.HTTP_404_NOT_FOUND)
        if claim.status != Claim.Status.SUBMITTED:
            return Response(
                {'detail': f'Only Submitted claims can be withdrawn (current: {claim.status}).'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reason = (request.data.get('reason') or 'Withdrawn by customer').strip()
        claim.status = Claim.Status.REJECTED
        claim.admin_remarks = f'Withdrawn by customer: {reason}'
        claim.approved_amount = 0
        claim.save(update_fields=['status', 'admin_remarks', 'approved_amount', 'updated_at'])
        ClaimStatusHistory.objects.create(
            claim=claim,
            status=Claim.Status.REJECTED,
            remarks=claim.admin_remarks,
            changed_by=request.user,
        )
        log_audit_event(
            actor=request.user,
            action='CLAIM_WITHDRAWN',
            entity_type='Claim',
            entity_id=claim.id,
            details={'claim_reference': claim.claim_reference, 'reason': reason},
            request=request,
        )
        return Response(ClaimSerializer(claim, context={'request': request}).data)
