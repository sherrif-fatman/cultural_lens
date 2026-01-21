from django.test import TestCase
from matdom_app.models import Subscription  # Import the Subscription model
from unittest.mock import patch
from matdom_app.tasks import send_subscription_email
from django.urls import reverse

class SubscriptionTestCase(TestCase):
    def setUp(self):
        self.valid_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'address': '123 Main St',
            'postcode': 'AB12 3CD',
            'telephone': '0123456789',
            'email': 'test@example.com',
            'consent': 'on'
        }

    @patch('advance7_app.tasks.send_subscription_email.delay')
    def test_subscription_with_celery(self, mock_send_subscription_email):
        # Mock the Celery task so it doesn't actually run
        response = self.client.post(reverse('subscribe_api'), data=self.valid_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Subscription.objects.filter(email=self.valid_data['email']).exists())

        # Ensure the Celery task was called
        mock_send_subscription_email.assert_called_once_with(self.valid_data['email'])

