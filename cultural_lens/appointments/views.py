# appointments/views.py
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta, timezone as dt_timezone
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Appointment
from .serializers import AppointmentSerializer, SlotOverlap
from .permissions import IsAdminOrCreateOnly
from .emails import (
    send_appointment_created,
    send_admin_notification,
    send_appointment_updated,
    send_appointment_cancelled,
)

# ---- Business-hours + availability helpers ----
UK_TZ = ZoneInfo(getattr(settings, "TIME_ZONE", "Europe/London"))
OPEN_HOUR  = 9     # inclusive
CLOSE_HOUR = 17    # hard boundary
STEP_MIN   = 15    # keep in sync with frontend

def business_window_for_local_date(local_date):
    """
    Return (start_local, end_local) for 09:00–17:00 *local UK time*.
    """
    start_local = datetime(local_date.year, local_date.month, local_date.day, OPEN_HOUR, 0, tzinfo=UK_TZ)
    end_local   = datetime(local_date.year, local_date.month, local_date.day, CLOSE_HOUR, 0, tzinfo=UK_TZ)
    return start_local, end_local

def generate_free_slots(local_date, duration_minutes: int):
    # Window in local time for iteration
    day_local_start, day_local_end = business_window_for_local_date(local_date)

    # Limit DB filter by the day's UTC window for performance
    day_start_utc = day_local_start.astimezone(dt_timezone.utc)
    day_end_utc   = day_local_end.astimezone(dt_timezone.utc)

    day_qs = Appointment.objects.filter(
        status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED],
        start_time__lt=day_end_utc,
        end_time__gt=day_start_utc,
    )

    latest_local_start = day_local_end - timedelta(minutes=duration_minutes)

    cur_local = day_local_start
    slots = []
    while cur_local <= latest_local_start:
        end_local = cur_local + timedelta(minutes=duration_minutes)
        # ⬇️ change these two lines
        cur_utc = cur_local.astimezone(dt_timezone.utc)
        end_utc = end_local.astimezone(dt_timezone.utc)

        if not day_qs.filter(start_time__lt=end_utc, end_time__gt=cur_utc).exists():
            slots.append(f"{cur_local.hour:02d}:{cur_local.minute:02d}")

        cur_local += timedelta(minutes=STEP_MIN)

    return slots


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all().order_by("start_time")
    serializer_class = AppointmentSerializer
    # Anyone can POST create; staff required for list/retrieve/update/destroy
    permission_classes = [IsAdminOrCreateOnly]

    # --- Public availability endpoint (no auth) ---
    @action(
        detail=False,
        methods=["get"],
        url_path="availability",
        permission_classes=[AllowAny],
    )
    def availability(self, request):
        """
        GET /api/appointments/availability?date=YYYY-MM-DD&duration=MINUTES
        -> { "available": ["09:00","09:15", ...] }
        """
        date_str = request.query_params.get("date")
        duration = int(request.query_params.get("duration") or 60)
        if not date_str:
            return Response({"detail": "Missing date=YYYY-MM-DD."}, status=400)
        if duration <= 0:
            return Response({"detail": "Duration must be positive minutes."}, status=400)

        try:
            y, m, d = map(int, date_str.split("-"))
            local_day = datetime(y, m, d, tzinfo=UK_TZ).date()
        except Exception:
            return Response({"detail": "Invalid date format. Use YYYY-MM-DD."}, status=400)

        slots = generate_free_slots(local_day, duration)
        return Response({"available": slots})

    # --- CRUD + email hooks ---

    def create(self, request, *args, **kwargs):
        """
        Create appointment. On overlap, return 409 with fresh availability so the UI can refresh.
        """
        with transaction.atomic():
            serializer = self.get_serializer(data=request.data)
            try:
                serializer.is_valid(raise_exception=True)
            except SlotOverlap:
                # Compute availability for the requested local date & duration
                slots = []
                try:
                    start_raw = serializer.initial_data.get("start_time")
                    end_raw   = serializer.initial_data.get("end_time")
                    # parse ISO; tolerate both aware strings and python datetimes
                    start_dt = start_raw
                    end_dt   = end_raw
                    if isinstance(start_dt, str):
                        start_dt = datetime.fromisoformat(start_dt)
                    if isinstance(end_dt, str):
                        end_dt = datetime.fromisoformat(end_dt)
                    if timezone.is_naive(start_dt):
                        start_dt = timezone.make_aware(start_dt)
                    if timezone.is_naive(end_dt):
                        end_dt   = timezone.make_aware(end_dt)

                    duration = int((end_dt - start_dt).total_seconds() // 60)
                    start_local_day = start_dt.astimezone(UK_TZ).date()
                    slots = generate_free_slots(start_local_day, duration)
                except Exception:
                    pass

                return Response(
                    {"detail": "Slot already taken.", "available": slots},
                    status=status.HTTP_409_CONFLICT,
                )

            # success path
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        appt = serializer.save(status=Appointment.Status.CONFIRMED)
        # email side-effects
        send_appointment_created(appt)
        send_admin_notification(appt)

    def perform_update(self, serializer):
        appt = serializer.save()
        send_appointment_updated(appt)

    def perform_destroy(self, instance):
        send_appointment_cancelled(instance)
        return super().perform_destroy(instance)

    # --- Public convenience endpoints (no auth needed) ---

    @action(
        detail=False,
        methods=["get"],
        url_path=r"cancel/(?P<token>[^/.]+)",
        permission_classes=[AllowAny],
    )
    def cancel_get(self, request, token=None):
        """Cancel via clickable link in email."""
        appt = get_object_or_404(Appointment, manage_token=token)
        if appt.status != Appointment.Status.CANCELLED:
            appt.status = Appointment.Status.CANCELLED
            appt.save(update_fields=["status", "updated_at"])
            send_appointment_cancelled(appt)
        return Response({"detail": "Cancelled."})

    @action(
        detail=False,
        methods=["post"],
        url_path=r"reschedule/(?P<token>[^/.]+)",
        permission_classes=[AllowAny],
    )
    def reschedule(self, request, token=None):
        """
        Reschedule with JSON body: {start_time, end_time} (ISO8601).
        Returns 409 on conflict with fresh availability.
        """
        appt = get_object_or_404(Appointment, manage_token=token)
        start = request.data.get("start_time")
        end   = request.data.get("end_time")
        if not start or not end:
            return Response(
                {"detail": "start_time and end_time required (ISO8601)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Reuse serializer validation (overlap, business hours, etc.)
        ser = AppointmentSerializer(appt, data={"start_time": start, "end_time": end}, partial=True)
        try:
            ser.is_valid(raise_exception=True)
        except SlotOverlap:
            # Build availability for the requested day/duration to guide user
            slots = []
            try:
                start_dt = datetime.fromisoformat(start) if isinstance(start, str) else start
                end_dt   = datetime.fromisoformat(end)   if isinstance(end, str)   else end
                if timezone.is_naive(start_dt): start_dt = timezone.make_aware(start_dt)
                if timezone.is_naive(end_dt):   end_dt   = timezone.make_aware(end_dt)
                duration = int((end_dt - start_dt).total_seconds() // 60)
                start_local_day = start_dt.astimezone(UK_TZ).date()
                slots = generate_free_slots(start_local_day, duration)
            except Exception:
                pass
            return Response(
                {"detail": "Slot already taken.", "available": slots},
                status=status.HTTP_409_CONFLICT,
            )

        appt = ser.save()

        # Auto-confirm if it was cancelled/pending
        if appt.status != Appointment.Status.CONFIRMED:
            appt.status = Appointment.Status.CONFIRMED
            appt.save(update_fields=["status", "updated_at"])

        send_appointment_updated(appt)
        return Response({"detail": "Rescheduled.", "appointment": ser.data})

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def upcoming(self, request):
        qs = Appointment.objects.filter(end_time__gte=timezone.now()).order_by("start_time")
        dt_from = request.query_params.get("from")
        dt_to   = request.query_params.get("to")
        if dt_from:
            parsed = parse_datetime(dt_from)
            if parsed:
                qs = qs.filter(start_time__gte=parsed)
        if dt_to:
            parsed = parse_datetime(dt_to)
            if parsed:
                qs = qs.filter(start_time__lte=parsed)
        ser = self.get_serializer(qs, many=True)
        return Response(ser.data)


# --- staff dashboard page ---

@staff_member_required
def dashboard(request):
    """Simple staff dashboard that uses API calls via JS."""
    return render(request, "dashboard.html")

def public_booking(request):
    return render(request, "appointments.html")

