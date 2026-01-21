from django.contrib import admin
from .models import ContactMessage

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "consent", "handled", "created_at")
    list_filter  = ("subject", "consent", "handled", "created_at")
    search_fields = ("name", "email", "company", "phone", "message")
    readonly_fields = ("created_at", "updated_at", "source_ip", "user_agent")
