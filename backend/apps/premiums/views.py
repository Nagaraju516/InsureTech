from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsCustomerRole
from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory
from apps.premiums.models import PremiumCalculation
from apps.premiums.serializers import PremiumCalculateInputSerializer, PremiumCalculationSerializer
from apps.premiums.services import ILLUSTRATIVE_DISCLAIMER, TIER_FACTORS, calculate_illustrative_premium


class CalculatePremiumView(APIView):
    """Public or authenticated illustrative premium calculator."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PremiumCalculateInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        category = InsuranceCategory.objects.filter(code=data['category_code']).first()
        if not category:
            return Response(
                {'detail': f"Insurance category '{data['category_code']}' is not configured."},
                status=status.HTTP_404_NOT_FOUND,
            )

        product = data.get('product')
        base_rate = product.base_rate_percent if product else None

        extras = {
            'family_members_count': data.get('family_members_count'),
            'pre_existing_conditions': data.get('pre_existing_conditions'),
            'smoker': data.get('smoker'),
            'occupation_risk': data.get('occupation_risk'),
            'critical_illness_rider': data.get('critical_illness_rider'),
            'vehicle_type': data.get('vehicle_type'),
            'vehicle_age_years': data.get('vehicle_age_years'),
            'coverage_type': data.get('coverage_type'),
            'no_claim_bonus_years': data.get('no_claim_bonus_years'),
            'property_type': data.get('property_type'),
            'property_value': str(data.get('property_value')) if data.get('property_value') else None,
            'building_age_years': data.get('building_age_years'),
            'fire_protection': data.get('fire_protection'),
            'natural_disaster_zone': data.get('natural_disaster_zone'),
        }

        result = calculate_illustrative_premium(
            category_code=data['category_code'],
            coverage_amount=data['coverage_amount'],
            duration_years=data['duration_years'],
            customer_age=data['customer_age'],
            coverage_tier=data['coverage_tier'],
            base_rate_percent=base_rate,
            extras=extras,
        )

        customer = None
        if request.user.is_authenticated and getattr(request.user, 'role', None) == 'CUSTOMER':
            customer, _ = Customer.objects.get_or_create(user=request.user)

        safe_payload = {
            k: (str(v) if k in ('coverage_amount', 'property_value') and v is not None else v)
            for k, v in data.items()
            if k != 'product'
        }

        calc = PremiumCalculation.objects.create(
            customer=customer,
            category=category,
            product=product,
            input_payload=safe_payload,
            base_premium=result['base_premium'],
            loading_amount=result['loading_amount'],
            discount_amount=result['discount_amount'],
            tax_rate_percent=result['tax_rate_percent'],
            tax_amount=result['tax_amount'],
            final_premium=result['final_premium'],
            breakdown=result['breakdown'],
            is_illustrative=True,
        )
        return Response(PremiumCalculationSerializer(calc).data, status=status.HTTP_200_OK)


class MyPremiumCalculationsView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomerRole]
    serializer_class = PremiumCalculationSerializer

    def get_queryset(self):
        customer, _ = Customer.objects.get_or_create(user=self.request.user)
        return PremiumCalculation.objects.filter(customer=customer).select_related('category', 'product')


class ComparePremiumTiersView(APIView):
    """Compare illustrative premiums across BASIC, STANDARD, and COMPREHENSIVE tiers."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PremiumCalculateInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        product = data.get('product')
        base_rate = product.base_rate_percent if product else None
        extras = {
            'family_members_count': data.get('family_members_count'),
            'pre_existing_conditions': data.get('pre_existing_conditions'),
            'smoker': data.get('smoker'),
            'occupation_risk': data.get('occupation_risk'),
            'critical_illness_rider': data.get('critical_illness_rider'),
            'vehicle_type': data.get('vehicle_type'),
            'vehicle_age_years': data.get('vehicle_age_years'),
            'coverage_type': data.get('coverage_type'),
            'no_claim_bonus_years': data.get('no_claim_bonus_years'),
            'property_type': data.get('property_type'),
            'property_value': str(data.get('property_value')) if data.get('property_value') else None,
            'building_age_years': data.get('building_age_years'),
            'fire_protection': data.get('fire_protection'),
            'natural_disaster_zone': data.get('natural_disaster_zone'),
        }
        tiers = []
        for tier in ('BASIC', 'STANDARD', 'COMPREHENSIVE'):
            quote = calculate_illustrative_premium(
                category_code=data['category_code'],
                coverage_amount=data['coverage_amount'],
                duration_years=data['duration_years'],
                customer_age=data['customer_age'],
                coverage_tier=tier,
                base_rate_percent=base_rate,
                extras=extras,
            )
            tiers.append(
                {
                    'tier': tier,
                    'base_premium': str(quote['base_premium']),
                    'loading_amount': str(quote['loading_amount']),
                    'discount_amount': str(quote['discount_amount']),
                    'tax_amount': str(quote['tax_amount']),
                    'final_premium': str(quote['final_premium']),
                }
            )
        return Response({'category_code': data['category_code'], 'tiers': tiers, 'is_illustrative': True})


class PremiumConfigView(APIView):
    """Returns configurable illustrative tax rate, tier multipliers, and transparent disclaimer."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(
            {
                'tax_rate_percent': float(settings.INSURETECH_SAMPLE_TAX_RATE),
                'tiers': {k: str(v) for k, v in TIER_FACTORS.items()},
                'disclaimer': ILLUSTRATIVE_DISCLAIMER,
                'is_illustrative': True,
            }
        )
