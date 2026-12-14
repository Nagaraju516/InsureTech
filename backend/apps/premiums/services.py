from decimal import Decimal, ROUND_HALF_UP
from django.conf import settings

ILLUSTRATIVE_DISCLAIMER = (
    'Illustrative demonstration formula for educational simulation only; '
    'not a real insurer underwriting quotation.'
)

TIER_FACTORS = {
    'BASIC': Decimal('0.90'),
    'STANDARD': Decimal('1.00'),
    'COMPREHENSIVE': Decimal('1.22'),
}


def _q(val: Decimal) -> Decimal:
    return val.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def calculate_illustrative_premium(
    *,
    category_code: str,
    coverage_amount: Decimal,
    duration_years: int = 1,
    customer_age: int = 30,
    coverage_tier: str = 'STANDARD',
    base_rate_percent: Decimal | None = None,
    extras: dict | None = None,
) -> dict:
    """
    Transparent category-specific illustrative premium calculator.
    Returns base_premium, loading_amount, discount_amount, tax_rate_percent,
    tax_amount, final_premium, and itemized breakdown.
    """
    extras = extras or {}
    code = category_code.upper()
    tier = (coverage_tier or 'STANDARD').upper()
    tier_factor = TIER_FACTORS.get(tier, Decimal('1.00'))

    default_rates = {
        'HEALTH': Decimal('1.80'),
        'LIFE': Decimal('0.65'),
        'VEHICLE': Decimal('2.40'),
        'PROPERTY': Decimal('0.45'),
    }
    rate = base_rate_percent if base_rate_percent is not None else default_rates.get(code, Decimal('1.20'))

    # Base annual premium = coverage * (rate / 100) * tier_factor
    annual_base = coverage_amount * (rate / Decimal('100')) * tier_factor
    # Multi-year tenure scaling (with built-in slight economies of scale)
    base_premium = _q(annual_base * Decimal(duration_years))

    loading_items = []
    discount_items = []
    loading_total = Decimal('0.00')
    discount_total = Decimal('0.00')

    # Shared multi-year tenure discount
    if duration_years >= 3:
        tenure_disc = _q(base_premium * Decimal('0.06'))
        discount_total += tenure_disc
        discount_items.append({'label': f'{duration_years}-Year Multi-Year Tenure Discount (6%)', 'amount': str(tenure_disc)})

    if code == 'HEALTH':
        family_members = int(extras.get('family_members_count') or 1)
        if family_members > 1:
            extra_members = family_members - 1
            fam_load = _q(base_premium * Decimal('0.22') * Decimal(extra_members))
            loading_total += fam_load
            loading_items.append({'label': f'Family Floater ({family_members} members)', 'amount': str(fam_load)})

        if customer_age > 45:
            age_factor = Decimal('0.18') if customer_age <= 60 else Decimal('0.35')
            age_load = _q(base_premium * age_factor)
            loading_total += age_load
            loading_items.append({'label': f'Age Band Loading (Age {customer_age})', 'amount': str(age_load)})
        elif customer_age <= 30:
            young_disc = _q(base_premium * Decimal('0.05'))
            discount_total += young_disc
            discount_items.append({'label': 'Young Adult Wellness Discount (5%)', 'amount': str(young_disc)})

        if extras.get('pre_existing_conditions'):
            pre_load = _q(base_premium * Decimal('0.20'))
            loading_total += pre_load
            loading_items.append({'label': 'Declared Pre-Existing Condition Loading (20%)', 'amount': str(pre_load)})

        if extras.get('smoker'):
            smoke_load = _q(base_premium * Decimal('0.15'))
            loading_total += smoke_load
            loading_items.append({'label': 'Tobacco / Smoker Loading (15%)', 'amount': str(smoke_load)})

    elif code == 'LIFE':
        if customer_age > 40:
            age_load = _q(base_premium * Decimal(min(customer_age - 40, 35)) * Decimal('0.015'))
            loading_total += age_load
            loading_items.append({'label': f'Mortality Age Loading (Age {customer_age})', 'amount': str(age_load)})

        if extras.get('smoker'):
            smoke_load = _q(base_premium * Decimal('0.25'))
            loading_total += smoke_load
            loading_items.append({'label': 'Smoker Risk Loading (25%)', 'amount': str(smoke_load)})

        occ_risk = str(extras.get('occupation_risk', 'LOW')).upper()
        if occ_risk == 'MEDIUM':
            occ_load = _q(base_premium * Decimal('0.10'))
            loading_total += occ_load
            loading_items.append({'label': 'Moderate Occupation Risk Loading (10%)', 'amount': str(occ_load)})
        elif occ_risk == 'HIGH':
            occ_load = _q(base_premium * Decimal('0.22'))
            loading_total += occ_load
            loading_items.append({'label': 'High Occupation Risk Loading (22%)', 'amount': str(occ_load)})

        if extras.get('critical_illness_rider'):
            rider_load = _q(base_premium * Decimal('0.12'))
            loading_total += rider_load
            loading_items.append({'label': 'Critical Illness Rider (12%)', 'amount': str(rider_load)})

    elif code == 'VEHICLE':
        vehicle_type = str(extras.get('vehicle_type', 'CAR')).upper()
        vehicle_age = int(extras.get('vehicle_age_years') or 2)
        cov_type = str(extras.get('coverage_type', 'COMPREHENSIVE')).upper()
        ncb_years = int(extras.get('no_claim_bonus_years') or 0)

        if cov_type == 'THIRD_PARTY':
            tp_disc = _q(base_premium * Decimal('0.35'))
            discount_total += tp_disc
            discount_items.append({'label': 'Third-Party Only Coverage Adjustment (-35%)', 'amount': str(tp_disc)})
        elif vehicle_type == 'TWO_WHEELER':
            tw_disc = _q(base_premium * Decimal('0.20'))
            discount_total += tw_disc
            discount_items.append({'label': 'Two-Wheeler Base Factor (-20%)', 'amount': str(tw_disc)})
        elif vehicle_type == 'COMMERCIAL':
            comm_load = _q(base_premium * Decimal('0.25'))
            loading_total += comm_load
            loading_items.append({'label': 'Commercial Vehicle Loading (+25%)', 'amount': str(comm_load)})

        if vehicle_age > 5:
            age_load = _q(base_premium * Decimal('0.14'))
            loading_total += age_load
            loading_items.append({'label': f'Vehicle Depreciation/Wear Loading ({vehicle_age} yrs)', 'amount': str(age_load)})

        if customer_age < 25:
            young_driver = _q(base_premium * Decimal('0.12'))
            loading_total += young_driver
            loading_items.append({'label': 'Young Driver Risk Loading (<25 yrs)', 'amount': str(young_driver)})

        if ncb_years > 0:
            ncb_pct = min(ncb_years * 5, 25)
            ncb_disc = _q(base_premium * (Decimal(ncb_pct) / Decimal('100')))
            discount_total += ncb_disc
            discount_items.append({'label': f'No-Claim Bonus ({ncb_pct}%)', 'amount': str(ncb_disc)})

    elif code == 'PROPERTY':
        prop_type = str(extras.get('property_type', 'APARTMENT')).upper()
        building_age = int(extras.get('building_age_years') or 5)
        if prop_type == 'COMMERCIAL':
            c_load = _q(base_premium * Decimal('0.30'))
            loading_total += c_load
            loading_items.append({'label': 'Commercial Property Usage (+30%)', 'amount': str(c_load)})
        if building_age > 15:
            b_load = _q(base_premium * Decimal('0.15'))
            loading_total += b_load
            loading_items.append({'label': f'Older Structure Loading ({building_age} yrs)', 'amount': str(b_load)})
        if extras.get('natural_disaster_zone'):
            nd_load = _q(base_premium * Decimal('0.20'))
            loading_total += nd_load
            loading_items.append({'label': 'Natural Disaster Zone Add-On (+20%)', 'amount': str(nd_load)})
        if extras.get('fire_protection', True):
            fp_disc = _q(base_premium * Decimal('0.08'))
            discount_total += fp_disc
            discount_items.append({'label': 'Certified Fire & Smoke Safety Discount (8%)', 'amount': str(fp_disc)})

    net_before_tax = max(Decimal('250.00'), _q(base_premium + loading_total - discount_total))
    tax_rate = Decimal(str(getattr(settings, 'INSURETECH_SAMPLE_TAX_RATE', 18.0)))
    tax_amount = _q(net_before_tax * (tax_rate / Decimal('100')))
    final_premium = _q(net_before_tax + tax_amount)

    return {
        'base_premium': base_premium,
        'loading_amount': _q(loading_total),
        'discount_amount': _q(discount_total),
        'net_premium_before_tax': net_before_tax,
        'tax_rate_percent': _q(tax_rate),
        'tax_amount': tax_amount,
        'final_premium': final_premium,
        'is_illustrative': True,
        'breakdown': {
            'category_code': code,
            'coverage_amount': str(_q(coverage_amount)),
            'duration_years': duration_years,
            'customer_age': customer_age,
            'coverage_tier': tier,
            'base_rate_percent': str(rate),
            'tier_factor': str(tier_factor),
            'loading_items': loading_items,
            'discount_items': discount_items,
            'net_before_tax': str(net_before_tax),
            'sample_tax_rate_percent': str(_q(tax_rate)),
            'tax_amount': str(tax_amount),
            'final_premium': str(final_premium),
            'disclaimer': ILLUSTRATIVE_DISCLAIMER,
        },
    }
