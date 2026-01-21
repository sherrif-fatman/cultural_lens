from django.urls import path
from . import views  # Import views from the api directory

urlpatterns = [
    path('contact/', views.contact_api, name='contact_api'),  # API path for contact form submissions
]

