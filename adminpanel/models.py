from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)
    date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)  # optional end date
    seats = models.PositiveIntegerField(default=100)  # total seats
    image = models.ImageField(upload_to='event_images/', null=True, blank=True)

    # Track registered users
    #attendees = models.ManyToManyField(User, related_name="registered_events", blank=True)
    attendees = models.ManyToManyField(User, related_name="adminpanel_registered_events", blank=True)

    @property
    def available_seats(self):
        return self.seats - self.attendees.count()

    @property
    def is_full(self):
        return self.available_seats <= 0

    @property
    def is_expired(self):
        end = self.end_date or self.date
        return timezone.now() > end

    def __str__(self):
        return self.title
