from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

# Create your models here.

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)
    date = models.DateTimeField()
    seats = models.PositiveIntegerField(default=100)
    image = models.ImageField(upload_to='event_images/', null=True, blank=True)  # add this

    '''def available_seats(self):
        registered_count = self.registration_set.count()
        return self.seats - registered_count'''
    
    '''def is_full(self):
        return self.available_seats() <= 0'''
    
    #attendees = models.ManyToManyField(User, blank=True)
    attendees = models.ManyToManyField(User, related_name="registered_events", blank=True)
    
    @property
    def available_seats(self):
        return self.seats - self.attendees.count()
    
    @property
    def is_full(self):
        return self.available_seats <= 0

    @property
    def is_expired(self):
        return self.date < timezone.now()

    def __str__(self):
        return self.title
    
    


class Registration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')  # avoids duplicate registration


    def __str__(self):
        return f"{self.user} - {self.event.title}"

