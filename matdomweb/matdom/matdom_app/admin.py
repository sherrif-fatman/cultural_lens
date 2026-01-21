from django.contrib import admin
from .models import Contact

# Register the Contact model
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'telephone', 'subject', 'message', 'created_at')  # Fields to display in the admin list view
    search_fields = ('name', 'email', 'subject')  # Enable search functionality

