# matdom_app/tasks.py
from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from .models import Contact

@shared_task
def send_email_task(contact_id: int):
    """Send admin notification about a new contact."""
    contact = Contact.objects.get(id=contact_id)
    recipients = getattr(settings, "CONTACT_RECIPIENTS", [])
    if not recipients:
        return  # nothing to do

    subject = f"New contact from {contact.name}"
    body = f"""
Name: {contact.name}
Email: {contact.email}
Telephone: {contact.telephone}
Subject: {contact.subject}

{contact.message}
""".strip()

    msg = EmailMultiAlternatives(
        subject=subject,
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=recipients,
        reply_to=[contact.email] if contact.email else None,
    )
    msg.send(fail_silently=False)

@shared_task
def send_confirmation_email_task(contact_id: int):
    """Send confirmation email to the sender."""
    contact = Contact.objects.get(id=contact_id)

    html_content = render_to_string("email_confirmation_template.html", {
        "name": contact.name,
        "message": contact.message,
    })
    msg = EmailMultiAlternatives(
        subject="Thank you for your query",
        body="Thank you for your query. We will contact you soon.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[contact.email],
        reply_to=[settings.DEFAULT_FROM_EMAIL],
    )
    msg.attach_alternative(html_content, "text/html")
    msg.send(fail_silently=False)
