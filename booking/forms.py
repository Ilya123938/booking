from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Event

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','first_name','last_name','email','password1','password2']

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'image', 'location', 'tickets', 'price', 'description', 'event_date']
        widgets = {
            'event_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
            'tickets': forms.NumberInput(),
        }

class PaymentForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, label="Number of Tickets")
