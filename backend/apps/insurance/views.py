from django.db.models import Count, Max, Min, Q
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole
from apps.analytics.services import log_audit_event
from apps.insurance.models import InsuranceCategory, InsuranceProduct
from apps.insurance.serializers import InsuranceCategorySerializer, InsuranceProductSerializer


class InsuranceCategoryListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = InsuranceCategorySerializer
    pagination_class = None

    def get_queryset(self):
        qs = InsuranceCategory.objects.annotate(
            product_count=Count('products', filter=Q(products__is_active=True)),
            min_base_rate_percent=Min('products__base_rate_percent', filter=Q(products__is_active=True)),
            max_coverage_limit=Max('products__max_coverage_amount', filter=Q(products__is_active=True)),
        )
        user = self.request.user
        if not (user and user.is_authenticated and getattr(user, 'is_admin_role', False)):
            qs = qs.filter(is_active=True)
        return qs.order_by('id')


class InsuranceCategoryDetailView(APIView):
    """Retrieve a single insurance category by numeric ID or category code (e.g. HEALTH)."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, code_or_id):
        qs = InsuranceCategory.objects.annotate(
            product_count=Count('products', filter=Q(products__is_active=True)),
            min_base_rate_percent=Min('products__base_rate_percent', filter=Q(products__is_active=True)),
            max_coverage_limit=Max('products__max_coverage_amount', filter=Q(products__is_active=True)),
        )
        if str(code_or_id).isdigit():
            cat = qs.filter(pk=int(code_or_id)).first()
        else:
            cat = qs.filter(code__iexact=str(code_or_id).strip()).first()
        if not cat:
            return Response({'detail': 'Insurance category not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(InsuranceCategorySerializer(cat).data)


class InsuranceProductListCreateView(generics.ListCreateAPIView):
    serializer_class = InsuranceProductSerializer
    search_fields = ['name', 'product_code', 'sub_type', 'summary', 'category__name']
    ordering_fields = ['id', 'name', 'base_rate_percent', 'min_coverage_amount', 'created_at']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated(), IsAdminRole()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        qs = InsuranceProduct.objects.select_related('category')
        user = self.request.user
        is_admin = bool(user and user.is_authenticated and getattr(user, 'is_admin_role', False))

        include_inactive = self.request.query_params.get('include_inactive', '').lower() in ('1', 'true')
        if not (is_admin and include_inactive):
            qs = qs.filter(is_active=True, category__is_active=True)

        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category__code__iexact=category.strip())

        sub_type = self.request.query_params.get('sub_type')
        if sub_type:
            qs = qs.filter(sub_type__icontains=sub_type.strip())

        return qs

    def perform_create(self, serializer):
        product = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action='PRODUCT_CREATED',
            entity_type='InsuranceProduct',
            entity_id=product.id,
            details={'product_code': product.product_code, 'name': product.name},
            request=self.request,
        )


class InsuranceProductDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = InsuranceProductSerializer
    queryset = InsuranceProduct.objects.select_related('category')

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH'):
            return [permissions.IsAuthenticated(), IsAdminRole()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        product = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action='PRODUCT_UPDATED',
            entity_type='InsuranceProduct',
            entity_id=product.id,
            details={'product_code': product.product_code, 'is_active': product.is_active},
            request=self.request,
        )


class InsuranceProductToggleActiveView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request, pk):
        product = InsuranceProduct.objects.filter(pk=pk).first()
        if not product:
            return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
        product.is_active = not product.is_active
        product.save(update_fields=['is_active', 'updated_at'])
        log_audit_event(
            actor=request.user,
            action='PRODUCT_STATUS_TOGGLED',
            entity_type='InsuranceProduct',
            entity_id=product.id,
            details={'product_code': product.product_code, 'is_active': product.is_active},
            request=request,
        )
        return Response(InsuranceProductSerializer(product).data)


class InsuranceProductCompareView(APIView):
    """Side-by-side comparison for 2 to 4 selected products."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        raw_ids = request.query_params.get('ids', '')
        try:
            ids = [int(item.strip()) for item in raw_ids.split(',') if item.strip()]
        except ValueError:
            return Response({'detail': 'Invalid product IDs.'}, status=status.HTTP_400_BAD_REQUEST)

        if len(ids) < 2 or len(ids) > 4:
            return Response(
                {'detail': 'Please select between 2 and 4 products to compare.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        products = InsuranceProduct.objects.select_related('category').filter(id__in=ids, is_active=True)
        serialized = InsuranceProductSerializer(products, many=True).data
        return Response({'count': len(serialized), 'products': serialized})
