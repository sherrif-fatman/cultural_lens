from django.contrib import admin
from django.http import HttpResponse
import csv
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "start_time", "end_time", "status", "reminder_sent", "created_at")
    list_filter  = ("status", "reminder_sent", "start_time", "created_at")
    search_fields = ("name", "email", "notes", "manage_token")
    readonly_fields = ("manage_token", "created_at", "updated_at")
    ordering = ("-start_time",)
    actions = ["export_csv", "mark_confirmed", "mark_cancelled", "send_reminder_now"]

    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="appointments.csv"'
        writer = csv.writer(response)
        writer.writerow([
            "ID", "Name", "Email", "Phone", "Status",
            "Start (UTC)", "End (UTC)", "Notes", "Created", "Updated"
        ])
        for a in queryset:
            writer.writerow([
                a.id, a.name, a.email, a.phone, a.status,
                a.start_time.isoformat(), a.end_time.isoformat(),
                a.notes.replace("\n", " ").strip(), a.created_at.isoformat(), a.updated_at.isoformat()
            ])
        return response
    export_csv.short_description = "Export selected to CSV"

    def mark_confirmed(self, request, queryset):
        updated = queryset.update(status=Appointment.Status.CONFIRMED)
        self.message_user(request, f"Confirmed {updated} appointment(s).")

    def mark_cancelled(self, request, queryset):
        updated = queryset.update(status=Appointment.Status.CANCELLED)
        self.message_user(request, f"Cancelled {updated} appointment(s).")

    def send_reminder_now(self, request, queryset):
        from .emails import send_appointment_reminder
        sent = 0
        for appt in queryset:
            send_appointment_reminder(appt)
            appt.reminder_sent = True
            appt.save(update_fields=["reminder_sent", "updated_at"])
            sent += 1
        self.message_user(request, f"Sent reminders for {sent} appointment(s).")
