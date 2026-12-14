from apps.analytics.models import AuditLog


def _extract_ip(request) -> str:
    if not request:
        return ''
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()[:45]
    return (request.META.get('REMOTE_ADDR') or '')[:45]


def log_audit_event(
    *,
    actor=None,
    action: str,
    entity_type: str,
    entity_id='',
    details: dict | None = None,
    request=None,
) -> AuditLog:
    role = getattr(actor, 'role', 'SYSTEM') if actor else 'SYSTEM'
    return AuditLog.objects.create(
        actor=actor if (actor and getattr(actor, 'is_authenticated', False)) else None,
        actor_role=role,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details or {},
        ip_address=_extract_ip(request),
    )
