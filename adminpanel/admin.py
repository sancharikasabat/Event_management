from django.contrib import admin
from .models import Event
from django.contrib.auth.models import User

# ===== Event Admin =====
class AttendeesInline(admin.TabularInline):
    model = Event.attendees.through
    extra = 0
    verbose_name = "Registered User"
    verbose_name_plural = "Registered Users"
    readonly_fields = ('user',)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'end_date', 'seats', 'available_seats_display', 'is_full_display')
    search_fields = ('title', 'description', 'attendees__username', 'attendees__email')
    list_filter = ('date',)
    inlines = [AttendeesInline]
    filter_horizontal = ('attendees',)

    def available_seats_display(self, obj):
        return obj.available_seats
    available_seats_display.short_description = "Available Seats"

    def is_full_display(self, obj):
        return obj.is_full
    is_full_display.boolean = True
    is_full_display.short_description = "Full"

# ===== User-centric Admin =====
class UserEventInline(admin.TabularInline):
    model = Event.attendees.through
    extra = 0
    verbose_name = "Event"
    verbose_name_plural = "Registered Events"
    readonly_fields = ('event',)

class CustomUserAdmin(admin.ModelAdmin):
    inlines = [UserEventInline]
    search_fields = ('username', 'email')

# Unregister default User admin and register custom one
from django.contrib.auth.admin import UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
