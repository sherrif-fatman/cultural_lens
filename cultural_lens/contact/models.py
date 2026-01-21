from django.db import models

from django.db import models

class ContactMessage(models.Model):
    class Subject(models.TextChoices):
        GENERAL = "general", "General enquiry"
        DISCOVERY = "discovery", "Discovery call follow-up"
        PARTNERSHIP = "partnership", "Partnership"
        CAREERS = "careers", "Careers"
        OTHER = "other", "Other"

    name = models.CharField(max_length=200)
    email = models.EmailField()
    company = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    subject = models.CharField(max_length=32, choices=Subject.choices, default=Subject.GENERAL)
    message = models.TextField()

    consent = models.BooleanField(default=False)  # only store if True
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    handled = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.name} <{self.email}> — {self.get_subject_display()}"
