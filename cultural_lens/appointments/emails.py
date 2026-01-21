from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from email.mime.text import MIMEText
from zoneinfo import ZoneInfo

UK_TZ = ZoneInfo("Europe/London")

def _site_url():
    return getattr(settings, "SITE_URL", "http://localhost:8000")

def _fmt(dt):
    # UK-local human format
    return timezone.localtime(dt, UK_TZ).strftime("%A %d %B %Y, %H:%M")

def _attach_ics(msg, appt, start_local, end_local, summary="Appointment"):
    """Attach an ICS calendar file with a proper filename."""
    ics = (
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Appointments//EN\n"
        "BEGIN:VEVENT\n"
        f"UID:{appt.id}@appointments\n"
        f"DTSTAMP:{timezone.now().strftime('%Y%m%dT%H%M%SZ')}\n"
        f"DTSTART:{start_local.strftime('%Y%m%dT%H%M%S')}\n"
        f"DTEND:{end_local.strftime('%Y%m%dT%H%M%S')}\n"
        f"SUMMARY:{summary} — {appt.name}\n"
        "END:VEVENT\nEND:VCALENDAR\n"
    )
    part = MIMEText(ics, "calendar")
    part.add_header("Content-Disposition", "attachment", filename="appointment.ics")
    msg.attach(part)

def send_appointment_created(appt):
    start_local = appt.start_time.astimezone(UK_TZ)
    end_local   = appt.end_time.astimezone(UK_TZ)

    subject = f"Your appointment request — {start_local:%a %d %b %Y, %H:%M}"
    text = (
        f"Hi {appt.name},\n\n"
        f"We’ve received your appointment request.\n"
        f"When: {_fmt(appt.start_time)} – {_fmt(appt.end_time)} (UK)\n\n"
        f"Cancel: {_site_url()}/api/appointments/cancel/{appt.manage_token}/\n"
    )

    ctx = {
        "brand_name": "Cultural Lens",
        "brand_logo": "https://www.cultural-lens.co.uk/static/images/cultural-lens-logo.png",
        "name": appt.name,
        "email": appt.email,
        "phone": appt.phone or "—",
        "notes": appt.notes or "—",
        "status": appt.status,
        "start_local": start_local,
        "end_local": end_local,
        "cancel_url": f"{_site_url()}/api/appointments/cancel/{appt.manage_token}/",
    }
    html = render_to_string("emails/appointment_created.html", ctx)

    msg = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@localhost"),
        to=[appt.email],
    )
    msg.attach_alternative(html, "text/html")

    _attach_ics(msg, appt, start_local, end_local, summary="Appointment with")
    msg.send(fail_silently=False)


def send_appointment_updated(appt):
    start_local = appt.start_time.astimezone(UK_TZ)
    end_local   = appt.end_time.astimezone(UK_TZ)

    subject = f"Your appointment was updated — {start_local:%a %d %b %Y, %H:%M}"
    text = (
        f"Hi {appt.name},\n\n"
        f"Your appointment time has changed.\n"
        f"New time: {_fmt(appt.start_time)} – {_fmt(appt.end_time)} (UK)\n\n"
        f"Cancel: {_site_url()}/api/appointments/cancel/{appt.manage_token}/\n"
    )

    ctx = {
        "brand_name": "Cultural Lens",
        "brand_logo": f"{_site_url()}/static/images/cultural-lens-logo.png",
        "name": appt.name,
        "email": appt.email,
        "phone": appt.phone or "—",
        "notes": appt.notes or "—",
        "status": appt.status,
        "start_local": start_local,
        "end_local": end_local,
        "cancel_url": f"{_site_url()}/api/appointments/cancel/{appt.manage_token}/",
    }
    html = render_to_string("emails/appointment_updated.html", ctx)

    msg = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@localhost"),
        to=[appt.email],
    )
    msg.attach_alternative(html, "text/html")

    _attach_ics(msg, appt, start_local, end_local, summary="Appointment (updated)")
    msg.send(fail_silently=False)


def send_appointment_cancelled(appt):
    start_local = appt.start_time.astimezone(UK_TZ)

    subject = f"Your appointment was cancelled — {start_local:%a %d %b %Y, %H:%M}"
    text = (
        f"Hi {appt.name},\n\n"
        f"Your appointment for {_fmt(appt.start_time)} (UK) has been cancelled.\n"
    )

    ctx = {
        "brand_name": "Cultural Lens",
        "brand_logo": f"{_site_url()}/static/images/cultural-lens-logo.png",
        "name": appt.name,
        "email": appt.email,
        "phone": appt.phone or "—",
        "notes": appt.notes or "—",
        "status": appt.status,
        "start_local": start_local,
    }
    html = render_to_string("emails/appointment_cancelled.html", ctx)

    msg = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@localhost"),
        to=[appt.email],
    )
    msg.attach_alternative(html, "text/html")

    # Not strictly needed for cancellations, but optional
    _attach_ics(msg, appt, start_local, start_local, summary="Appointment (cancelled)")
    msg.send(fail_silently=False)

def send_admin_notification(appt):
    """
    Notify the admin about a new appointment. No-op if ADMIN_EMAIL is not set.
    Supports either ADMIN_EMAIL (single) or ADMIN_EMAILS (list/tuple).
    """
    to_single = getattr(settings, "ADMIN_EMAIL", None)
    to_many = getattr(settings, "ADMIN_EMAILS", None)

    if to_many:
        recipients = list(to_many)
    elif to_single:
        recipients = [to_single]
    else:
        return  # nothing configured

    start_local = appt.start_time.astimezone(UK_TZ)
    end_local = appt.end_time.astimezone(UK_TZ)

    subject = f"[Admin] New appointment — {start_local:%a %d %b %Y, %H:%M} (UK)"
    text = (
        f"New appointment created\n\n"
        f"Name: {appt.name}\n"
        f"Email: {appt.email}\n"
        f"Phone: {appt.phone or '—'}\n"
        f"When: {start_local:%A %d %B %Y, %H:%M} – {end_local:%H:%M} (UK)\n"
        f"Status: {appt.status}\n"
        f"Notes:\n{appt.notes or '—'}\n"
    )

    EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@localhost"),
        to=recipients,
    ).send(fail_silently=False)
