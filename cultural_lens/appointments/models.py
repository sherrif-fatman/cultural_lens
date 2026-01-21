from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timezone as dt_timezone
import secrets

def generate_manage_token():
    return secrets.token_urlsafe(32)

class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    notes = models.TextField(blank=True)

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.CONFIRMED)

    manage_token = models.CharField(
        max_length=64,
        default=generate_manage_token,
        unique=True,
        editable=False,
    )
    reminder_sent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_time"]
        indexes = [
            models.Index(fields=["start_time"]),
            models.Index(fields=["end_time"]),
            models.Index(fields=["email"]),
            models.Index(fields=["manage_token"]),
        ]

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")
        clash = Appointment.objects.exclude(pk=self.pk).filter(
            status__in=[self.Status.PENDING, self.Status.CONFIRMED],
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        )
        if clash.exists():
            raise ValidationError("This time overlaps an existing appointment.")

    def save(self, *args, **kwargs):
        # Normalize start_time to UTC
        if timezone.is_naive(self.start_time):
            self.start_time = timezone.make_aware(self.start_time, dt_timezone.utc)
        else:
            self.start_time = self.start_time.astimezone(dt_timezone.utc)

        # Normalize end_time to UTC
        if timezone.is_naive(self.end_time):
            self.end_time = timezone.make_aware(self.end_time, dt_timezone.utc)
        else:
            self.end_time = self.end_time.astimezone(dt_timezone.utc)

        # Model-level validation (overlap + ordering)
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} @ {timezone.localtime(self.start_time):%Y-%m-%d %H:%M}"
