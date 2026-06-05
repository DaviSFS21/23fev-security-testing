from django.conf import settings


def security_flags(request):
    """Expoe SECURE_MODE para os templates (banner e logica de escape)."""
    return {"secure_mode": settings.SECURE_MODE}
