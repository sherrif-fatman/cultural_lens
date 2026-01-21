from django.shortcuts import render
from django.http import JsonResponse
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from .forms import ContactForm
from .models import Contact
from .tasks import send_email_task  # <-- add this
import requests
from django.views.decorators.http import require_POST
import logging, requests
from matdom_app.tasks import send_confirmation_email_task

logger = logging.getLogger(__name__)

def home(request):
    return render(request, 'home.html')


def services(request):
    return render(request, 'services.html')


def pricing(request):
    return render(request, 'pricing.html')


def portfolio(request):
    return render(request, 'portfolio.html')

def terms(request):
    return render(request, 'terms.html')


def contact(request):
    if request.method == 'POST':
        try:
            form = ContactForm(request.POST)
            if not form.is_valid():
                return JsonResponse(
                    {'message': 'Error in form submission.', 'errors': form.errors},
                    status=400
                )

            # Extract only the fields your model actually has
            cd = form.cleaned_data
            contact = Contact(
                name=cd['name'],
                email=cd['email'],
                telephone=cd['telephone'],
                subject=cd['subject'],
                message=cd['message'],
            )
            contact.save()

            send_email_task.delay(contact.id)
            send_confirmation_email_task.delay(contact.id)

            return JsonResponse({'message': 'Success! Your message has been sent.'}, status=200)

        except Exception:
            logger.exception("Contact submit failed")
            return JsonResponse({'error': 'Server error while sending message.'}, status=500)

    site_key = getattr(settings, 'RECAPTCHA_SITE_KEY', '') or getattr(settings, 'RECAPTCHA_PUBLIC_KEY', '')
    return render(request, 'contact.html', {
        'form': ContactForm(),
        'recaptcha_site_key': site_key,
    })


