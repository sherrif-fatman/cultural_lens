# contact/utils.py
import os
from django.conf import settings
from django.core.mail import EmailMessage, get_connection

def send_ops_mail(subject, body, to_email=None):
    to_email = to_email or settings.CONTACT_INBOX
    # If you want to force the "support" account from settings.EMAIL_ACCOUNTS:
    acct = settings.EMAIL_ACCOUNTS.get("support", {})
    username = os.getenv("EMAIL_HOST_USER") or acct.get("EMAIL_HOST_USER")
    password = os.getenv("EMAIL_HOST_PASSWORD") or acct.get("EMAIL_HOST_PASSWORD")
    from_email = acct.get("DEFAULT_FROM_EMAIL") or settings.DEFAULT_FROM_EMAIL

    with get_connection(
        backend=settings.EMAIL_BACKEND,
        host=settings.EMAIL_HOST,
        port=settings.EMAIL_PORT,
        username=username,
        password=password,
        use_ssl=getattr(settings, "EMAIL_USE_SSL", False),
        use_tls=getattr(settings, "EMAIL_USE_TLS", False),
        timeout=getattr(settings, "EMAIL_TIMEOUT", 20),
    ) as conn:
        EmailMessage(subject, body, from_email, [to_email], connection=conn).send(fail_silently=False)