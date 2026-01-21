# matdom_app/forms.py
from django import forms
from django_recaptcha.fields import ReCaptchaField
from django_recaptcha.widgets import ReCaptchaV3

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'w-full p-3 rounded-md text-black', 'placeholder': 'Your Name'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'w-full p-3 rounded-md text-black', 'placeholder': 'Your Email'
    }))
    telephone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={
        'class': 'w-full p-3 rounded-md text-black', 'placeholder': 'Your Telephone'
    }))
    subject = forms.CharField(max_length=200, widget=forms.TextInput(attrs={
        'class': 'w-full p-3 rounded-md text-black', 'placeholder': 'Subject'
    }))
    message = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'w-full p-3 rounded-md text-black', 'rows': 5, 'placeholder': 'Your Message'
    }))

     # reCAPTCHA v3: keep this (correct)
    captcha = ReCaptchaField(widget=ReCaptchaV3(action='contact'))  


