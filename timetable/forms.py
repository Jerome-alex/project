from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Message

class LoginForm(AuthenticationForm):
    username = forms.CharField(max_length=150)

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['subject','body','reason']
