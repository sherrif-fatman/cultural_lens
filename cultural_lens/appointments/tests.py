# from datetime import timedelta
# from django.test import TestCase, override_settings
# from django.utils import timezone
# from rest_framework.test import APIClient
# from .models import Appointment

# @override_settings(
#     EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
#     SITE_URL="http://testserver",
#     TIME_ZONE="Europe/London",
#     USE_TZ=True,
# )
# class AppointmentFlowTests(TestCase):
#     def setUp(self):
#         self.client = APIClient()

#     def test_create_cancel_reschedule_flow(self):
#         start = timezone.now() + timedelta(days=2)
#         end = start + timedelta(minutes=30)

#         # Create
#         payload = {
#             "name": "Alice",
#             "email": "alice@example.com",
#             "phone": "",
#             "start_time": start.isoformat(),
#             "end_time": end.isoformat(),
#             "notes": "first booking",
#         }
#         r = self.client.post("/api/appointments/", payload, format="json")
#         self.assertEqual(r.status_code, 201, r.content)
#         appt = Appointment.objects.get(id=r.data["id"])

#         # Email(s) sent
#         from django.core import mail
#         self.assertGreaterEqual(len(mail.outbox), 1)

#         # Cancel via token link
#         rc = self.client.get(f"/api/appointments/cancel/{appt.manage_token}/")
#         self.assertEqual(rc.status_code, 200, rc.content)
#         appt.refresh_from_db()
#         self.assertEqual(appt.status, Appointment.Status.CANCELLED)

#         # Reschedule via token (auto-confirms)
#         new_start = start + timedelta(days=1)
#         new_end = new_start + timedelta(minutes=30)
#         rr = self.client.post(
#             f"/api/appointments/reschedule/{appt.manage_token}/",
#             {"start_time": new_start.isoformat(), "end_time": new_end.isoformat()},
#             format="json",
#         )
#         self.assertEqual(rr.status_code, 200, rr.content)
#         appt.refresh_from_db()
#         self.assertEqual(appt.start_time.replace(microsecond=0), new_start.replace(microsecond=0))
#         self.assertEqual(appt.end_time.replace(microsecond=0), new_end.replace(microsecond=0))
#         self.assertEqual(appt.status, Appointment.Status.CONFIRMED)

#     def test_overlap_rejected(self):
#         start = timezone.now() + timedelta(days=3)
#         end = start + timedelta(minutes=30)
#         a1 = Appointment.objects.create(
#             name="A", email="a@example.com", start_time=start, end_time=end
#         )

#         # Attempt overlapping booking
#         r = self.client.post("/api/appointments/", {
#             "name": "B", "email": "b@example.com",
#             "start_time": (start + timedelta(minutes=10)).isoformat(),
#             "end_time":   (end + timedelta(minutes=10)).isoformat(),
#             "notes": ""
#         }, format="json")
#         self.assertEqual(r.status_code, 400, r.content)

#     def test_upcoming_endpoint(self):
#         now = timezone.now()
#         # past appt
#         Appointment.objects.create(
#             name="Past", email="p@example.com",
#             start_time=now - timedelta(days=2), end_time=now - timedelta(days=2, minutes=-30)
#         )
#         # future appt
#         future = Appointment.objects.create(
#             name="Future", email="f@example.com",
#             start_time=now + timedelta(days=1), end_time=now + timedelta(days=1, minutes=30)
#         )
#         r = self.client.get("/api/appointments/upcoming/")
#         self.assertEqual(r.status_code, 200, r.content)
#         ids = [item["id"] for item in r.json()]
#         self.assertIn(future.id, ids)

