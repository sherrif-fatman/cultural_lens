import json
import logging
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render
from .models import ContactMessage
from django.core.mail import send_mail
from django.conf import settings
from contact.utils import send_ops_mail

logger = logging.getLogger(__name__)

def contact_page(request):
    # uses config/templates/contact.html
    return render(request, "contact.html")

@require_POST
def contact_submit(request):
    import json

    # 1) Parse JSON
    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"detail": "Invalid JSON."}, status=400)

    # 2) Honeypot
    if (data.get("website") or "").strip():
        return JsonResponse({"detail": "OK"}, status=201)

    # 3) Basic validation
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()
    if not name or not email or not message:
        return JsonResponse({"detail": "Name, email and message are required."}, status=400)

    # 4) Normalize subject + consent
    subject_raw = (data.get("subject") or "general").strip().lower()
    valid_subjects = dict(ContactMessage.Subject.choices).keys()
    subject = subject_raw if subject_raw in valid_subjects else ContactMessage.Subject.GENERAL
    consent = bool(data.get("consent"))

    # 5) Build email
    subj_map = {
        "general": "General enquiry",
        "discovery": "Discovery call follow-up",
        "partnership": "Partnership",
        "careers": "Careers",
        "other": "Other",
    }
    subject_line = f"[Contact] {subj_map.get(subject, 'General enquiry')}"
    body = "\n".join([
        f"Name: {name}",
        f"Email: {email}",
        f"Company: {(data.get('company') or '').strip() or '-'}",
        f"Phone: {(data.get('phone') or '').strip() or '-'}",
        f"Subject: {subj_map.get(subject, 'General enquiry')}",
        "",
        message,
        "",
        f"Consent to store: {consent}",
        f"IP: {request.META.get('REMOTE_ADDR') or '-'}",
        f"UA: {request.META.get('HTTP_USER_AGENT', '')[:200] or '-'}",
    ])

    # 6) Send email (non-blocking for the response)
    try:
        send_ops_mail(subject_line, body)
    except Exception:
        logger.exception("Contact email failed to send")

    # 7) Persist only if consent was given
    if consent:
        ContactMessage.objects.create(
            name=name,
            email=email,
            company=(data.get("company") or "").strip(),
            phone=(data.get("phone") or "").strip(),
            subject=subject,
            message=message,
            consent=True,
            source_ip=request.META.get("REMOTE_ADDR"),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
        )

    # 8) Done
    return JsonResponse({"detail": "Received"}, status=201)

