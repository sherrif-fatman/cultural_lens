from django.test import TestCase

# contact/tests/test_contact.py
import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from django.test.utils import override_settings

from contact.models import ContactMessage

CONTACT_URL = "/contact/submit/"  # keep in sync with urls.py

class ContactSubmitTests(TestCase):
    def post(self, payload):
        return self.client.post(
            CONTACT_URL,
            data=json.dumps(payload),
            content_type="application/json",
        )

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")  # mock our helper
    def test_submit_without_consent_sends_email_no_db(self, mock_send_mail):
        payload = {
            "name": "Alice",
            "email": "alice@example.com",
            "message": "Hello!",
            "subject": "general",
            "consent": False,
            "website": "",  # honeypot empty
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_called_once()
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_submit_with_consent_sends_email_and_persists(self, mock_send_mail):
        payload = {
            "name": "Bob",
            "email": "bob@example.com",
            "message": "Please call me.",
            "subject": "partnership",
            "company": "ACME",
            "phone": "01234 567890",
            "consent": True,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_called_once()

        self.assertEqual(ContactMessage.objects.count(), 1)
        obj = ContactMessage.objects.first()
        self.assertEqual(obj.name, "Bob")
        self.assertEqual(obj.email, "bob@example.com")
        self.assertEqual(obj.company, "ACME")
        self.assertEqual(obj.phone, "01234 567890")
        self.assertEqual(obj.subject, "partnership")
        self.assertTrue(obj.consent)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_honeypot_blocks_processing(self, mock_send_mail):
        payload = {
            "name": "Mallory",
            "email": "mal@example.com",
            "message": "spam?",
            "subject": "general",
            "consent": True,
            "website": "http://bot.example",  # filled -> treat as bot
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_not_called()
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_missing_required_fields_400(self):
        payload = {
            "name": "",
            "email": "x@example.com",
            "message": "",   # missing
            "subject": "general",
            "consent": False,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 400)
        self.assertIn("required", r.json().get("detail", "").lower())

    def test_invalid_json_400(self):
        r = self.client.post(CONTACT_URL, data="{not json", content_type="application/json")
        self.assertEqual(r.status_code, 400)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_subject_normalization_unknown_defaults_to_general(self, mock_send_mail):
        payload = {
            "name": "Zoe",
            "email": "zoe@example.com",
            "message": "hello",
            "subject": "something-wild",  # not in choices
            "consent": True,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.first().subject, "general")
# contact/tests/test_contact.py
import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from django.test.utils import override_settings

from contact.models import ContactMessage

CONTACT_URL = "/contact/submit/"  # keep in sync with urls.py

class ContactSubmitTests(TestCase):
    def post(self, payload):
        return self.client.post(
            CONTACT_URL,
            data=json.dumps(payload),
            content_type="application/json",
        )

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")  # mock our helper
    def test_submit_without_consent_sends_email_no_db(self, mock_send_mail):
        payload = {
            "name": "Alice",
            "email": "alice@example.com",
            "message": "Hello!",
            "subject": "general",
            "consent": False,
            "website": "",  # honeypot empty
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_called_once()
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_submit_with_consent_sends_email_and_persists(self, mock_send_mail):
        payload = {
            "name": "Bob",
            "email": "bob@example.com",
            "message": "Please call me.",
            "subject": "partnership",
            "company": "ACME",
            "phone": "01234 567890",
            "consent": True,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_called_once()

        self.assertEqual(ContactMessage.objects.count(), 1)
        obj = ContactMessage.objects.first()
        self.assertEqual(obj.name, "Bob")
        self.assertEqual(obj.email, "bob@example.com")
        self.assertEqual(obj.company, "ACME")
        self.assertEqual(obj.phone, "01234 567890")
        self.assertEqual(obj.subject, "partnership")
        self.assertTrue(obj.consent)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_honeypot_blocks_processing(self, mock_send_mail):
        payload = {
            "name": "Mallory",
            "email": "mal@example.com",
            "message": "spam?",
            "subject": "general",
            "consent": True,
            "website": "http://bot.example",  # filled -> treat as bot
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        mock_send_mail.assert_not_called()
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_missing_required_fields_400(self):
        payload = {
            "name": "",
            "email": "x@example.com",
            "message": "",   # missing
            "subject": "general",
            "consent": False,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 400)
        self.assertIn("required", r.json().get("detail", "").lower())

    def test_invalid_json_400(self):
        r = self.client.post(CONTACT_URL, data="{not json", content_type="application/json")
        self.assertEqual(r.status_code, 400)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("contact.views.send_ops_mail")
    def test_subject_normalization_unknown_defaults_to_general(self, mock_send_mail):
        payload = {
            "name": "Zoe",
            "email": "zoe@example.com",
            "message": "hello",
            "subject": "something-wild",  # not in choices
            "consent": True,
            "website": "",
        }
        r = self.post(payload)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.first().subject, "general")

