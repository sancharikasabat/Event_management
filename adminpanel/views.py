from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from events.models import Event
from .forms import EventForm
from django.contrib import messages
from django.http import HttpResponse
import openpyxl

# -------------------
# Helper: Only allow staff/admin
# -------------------
def is_admin(user):
    return user.is_staff

# -------------------
# Admin Dashboard
# -------------------
@login_required(login_url='/login/')
@user_passes_test(is_admin)
def dashboard(request):
    events = Event.objects.all().order_by('date')
    return render(request, "adminpanel/dashboard.html", {"events": events})

# -------------------
# Add Event
# -------------------
@login_required(login_url='/login/')
@user_passes_test(is_admin)
def add_event(request):
    if request.method == "POST":
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Event added successfully!")
            return redirect('dashboard')  # Redirect to dashboard after saving
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EventForm()

    return render(request, "adminpanel/add_event.html", {"form": form})

# -------------------
# Edit Event
# -------------------
@login_required(login_url='/login/')
@user_passes_test(is_admin)
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.method == "POST":
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EventForm(instance=event)

    return render(request, 'adminpanel/edit_event.html', {'form': form, 'event': event})

# -------------------
# Delete Event
# -------------------
@login_required(login_url='/login/')
@user_passes_test(is_admin)
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.method == "POST":
        event.delete()
        messages.success(request, "Event deleted successfully!")
        return redirect('dashboard')

    return render(request, 'adminpanel/delete_event.html', {'event': event})

# -------------------
# Export Event Attendees to Excel
# -------------------
@login_required(login_url='/login/')
@user_passes_test(is_admin)
def export_event_users(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Registered Users"

    # Event details header
    ws.append(["Event Title", event.title])
    ws.append(["Event Date", event.date.strftime("%Y-%m-%d %H:%M")])
    ws.append(["Total Seats", event.seats])
    ws.append(["Available Seats", event.available_seats])
    ws.append([])

    # Table header
    ws.append(["Username", "Email", "Full Name"])

    # Users
    for user in event.attendees.all():
        ws.append([user.username, user.email, user.get_full_name()])

    # Response
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    filename = f"{event.title}_registrations.xlsx"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response
