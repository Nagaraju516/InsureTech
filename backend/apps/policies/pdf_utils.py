"""Local ReportLab PDF generators for Policy Certificates and Simulated Payment Receipts."""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


NAVY = colors.HexColor('#0B1F3A')
TEAL = colors.HexColor('#0D9488')
SLATE_BG = colors.HexColor('#F8FAFC')
BORDER = colors.HexColor('#CBD5E1')


def _build_pdf_document(title: str, subtitle: str, rows: list[tuple[str, str]], footer_note: str) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    elements = []
    header_table = Table(
        [[Paragraph(f'<font color="white" size="16"><b>InsureTech</b></font><br/><font color="#99F6E4" size="10">{subtitle}</font>', styles['Normal'])]],
        colWidths=[515],
    )
    header_table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (-1, -1), NAVY),
                ('LEFTPADDING', (0, 0), (-1, -1), 16),
                ('RIGHTPADDING', (0, 0), (-1, -1), 16),
                ('TOPPADDING', (0, 0), (-1, -1), 14),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
            ]
        )
    )
    elements.append(header_table)
    elements.append(Spacer(1, 14))
    elements.append(Paragraph(f'<b>{title}</b>', styles['Heading2']))
    elements.append(Spacer(1, 10))

    table_data = [[Paragraph(f'<b>{k}</b>', styles['Normal']), Paragraph(str(v), styles['Normal'])] for k, v in rows]
    detail_table = Table(table_data, colWidths=[180, 335])
    detail_table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (0, -1), SLATE_BG),
                ('GRID', (0, 0), (-1, -1), 0.6, BORDER),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(detail_table)
    elements.append(Spacer(1, 18))
    elements.append(Paragraph(f'<font color="#475569" size="8.5">{footer_note}</font>', styles['Normal']))

    doc.build(elements)
    buffer.seek(0)
    return buffer


def build_policy_certificate_pdf(policy) -> BytesIO:
    holder = policy.policy_holder
    asset_info = holder.nominee_name or holder.vehicle_registration or holder.property_address or 'Self / Primary Insured'
    rows = [
        ('Policy Number', policy.policy_number),
        ('Status', policy.status),
        ('Customer', policy.customer.user.get_full_name() or policy.customer.user.username),
        ('Insured Holder', f'{holder.full_name} ({holder.relationship})'),
        ('Category & Product', f'{policy.product.category.name} — {policy.product.name} ({policy.product.product_code})'),
        ('Coverage Tier', policy.coverage_tier),
        ('Sum Insured', f'INR {policy.coverage_amount:,.2f}'),
        ('Illustrative Premium', f'INR {policy.premium_amount:,.2f}'),
        ('Policy Tenure', f'{policy.duration_years} year(s) ({policy.start_date} to {policy.end_date})'),
        ('Nominee / Insured Asset', asset_info),
    ]
    note = (
        'Disclaimer: This certificate is generated locally by InsureTech for educational and demonstration purposes. '
        'Premiums and coverage terms are illustrative and do not constitute an official insurer contract.'
    )
    return _build_pdf_document(
        title='Policy Coverage Schedule & Certificate',
        subtitle='Intelligent Insurance Management Platform · Local Policy Document',
        rows=rows,
        footer_note=note,
    )


def build_payment_receipt_pdf(payment) -> BytesIO:
    rows = [
        ('Receipt Number', payment.receipt_number),
        ('Transaction Reference', payment.transaction_reference),
        ('Payment Status', payment.status),
        ('Customer', payment.customer.user.get_full_name() or payment.customer.user.username),
        ('Policy Number', payment.policy.policy_number),
        ('Insurance Plan', payment.policy.product.name),
        ('Amount', f'INR {payment.amount:,.2f}'),
        ('Payment Method', payment.payment_method),
        ('Timestamp', payment.paid_at.strftime('%Y-%m-%d %H:%M:%S UTC') if payment.paid_at else payment.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')),
    ]
    if payment.failure_reason:
        rows.append(('Failure Reason', payment.failure_reason))
    note = (
        'Cash-Free Demonstration Receipt: Generated locally by InsureTech Simulated Payment Gateway. '
        'No real monetary debit or payment card storage occurred.'
    )
    return _build_pdf_document(
        title='Simulated Payment Transaction Receipt',
        subtitle='Cash-Free Local Gateway · Official Demonstration Receipt',
        rows=rows,
        footer_note=note,
    )
