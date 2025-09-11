from django import forms
from events.models import Event   # Import Event model

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'seats', 'image']
