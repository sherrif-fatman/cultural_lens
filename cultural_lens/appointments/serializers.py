from datetime import datetime, date, timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from .models import Appointment

# --- config aligned with frontend ---
UK_TZ = ZoneInfo("Europe/London")
OPEN_HOUR  = 9
CLOSE_HOUR = 17  # hard boundary (latest end is 17:00)

class SlotOverlap(Exception):
    """Raised when a requested slot overlaps an existing appointment."""
    pass

def business_window_for(local_day: date):
    """
    Build the 09:00–17:00 window for the given local UK day, return as UTC datetimes.
    """
    start_local = datetime(local_day.year, local_day.month, local_day.day, OPEN_HOUR, 0, tzinfo=UK_TZ)
    end_local   = datetime(local_day.year, local_day.month, local_day.day, CLOSE_HOUR, 0, tzinfo=UK_TZ)
    return start_local.astimezone(dt_timezone.utc), end_local.astimezone(dt_timezone.utc)

def overlaps_existing(start_utc, end_utc, exclude_pk=None):
    """
    True if any blocking appointment overlaps [start_utc, end_utc).
    Blocks only PENDING/CONFIRMED (CANCELLED does not).
    """
    qs = Appointment.objects.filter(
        status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED],
        start_time__lt=end_utc,
        end_time__gt=start_utc,
    )
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    return qs.exists()

class AppointmentSerializer(serializers.ModelSerializer):
    phone = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = Appointment
        fields = [
            "id", "name", "email", "phone",
            "start_time", "end_time", "notes",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "created_at", "updated_at"]

    def validate_phone(self, v):
        # Model CharField is non-nullable; normalize None -> "" and trim.
        return (v or "").strip()

    def validate(self, attrs):
        """
        - start/end required
        - accept naive inputs as UK local and make them timezone-aware (Europe/London)
        - enforce same-day + fully within 09:00–17:00 UK
        - block overlaps with existing PENDING/CONFIRMED
        - raise SlotOverlap for views to map to HTTP 409
        """
        inst = getattr(self, "instance", None)
        start = attrs.get("start_time", getattr(inst, "start_time", None))
        end   = attrs.get("end_time",   getattr(inst, "end_time",   None))
        notes = (attrs.get("notes", getattr(inst, "notes", "")) or "").strip()

        if not start or not end:
            raise serializers.ValidationError({"detail": "Start and end are required."})

        # Accept naive inputs as UK local wall time
        if timezone.is_naive(start):
            start = start.replace(tzinfo=UK_TZ)
            attrs["start_time"] = start
        if timezone.is_naive(end):
            end = end.replace(tzinfo=UK_TZ)
            attrs["end_time"] = end

        if end <= start:
            raise serializers.ValidationError({"detail": "End time must be after start time."})
        if not notes:
            raise serializers.ValidationError({"notes": "Please add a brief note about your appointment."})

        # Enforce same local day and 09:00–17:00 window in UK time
        start_local = start.astimezone(UK_TZ)
        end_local   = end.astimezone(UK_TZ)
        if start_local.date() != end_local.date():
            raise serializers.ValidationError({"detail": "Appointments must start and end on the same day."})

        window_start_utc, window_end_utc = business_window_for(start_local.date())

        # Compare using UTC bounds (start/end can be any tz-aware; comparison is safe)
        if not (window_start_utc <= start < window_end_utc and window_start_utc < end <= window_end_utc):
            raise serializers.ValidationError({"detail": "Appointments must be within 09:00–17:00 UK time."})

        # Overlap check using UTC to match DB storage
        start_utc = start.astimezone(dt_timezone.utc)
        end_utc   = end.astimezone(dt_timezone.utc)
        exclude_pk = inst.pk if inst else None
        if overlaps_existing(start_utc, end_utc, exclude_pk=exclude_pk):
            raise SlotOverlap("Slot already taken.")

        # Persist normalized, tz-aware datetimes back into attrs so .save() uses them
        attrs["start_time"] = start
        attrs["end_time"] = end
        attrs["notes"] = notes
        return attrs

    def create(self, validated_data):
        # Model default status is CONFIRMED; keep that behavior.
        return super().create(validated_data)

    