from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from adminpanel.models import Event  # Import Event from adminpanel
from .models import Registration
from contact.models import ContactMessage

# -------------------
# Static Pages
# -------------------
def about(request):
    return render(request, 'events/about.html')

#def contact(request):
#    return render(request, 'events/contact.html')
def contact(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        message_text = request.POST.get("message", "").strip()

        if name and email and message_text:
            try:
                # Save the message
                contact_obj = ContactMessage.objects.create(
                    name=name,
                    email=email,
                    message=message_text
                )
                messages.success(request, "Your message has been sent successfully!")
                return redirect('contact')  # redirects to the same page
            except Exception as e:
                messages.error(request, f"Error saving message: {e}")
        else:
            messages.error(request, "Please fill all fields.")

    return render(request, "contact/contact.html")


# -------------------
# Home / Event Views
# -------------------
def home(request):
    """Show the latest 3 upcoming events (from either events or adminpanel) with registration info."""
    events = []

    # Import Event models
    try:
        from events.models import Event as EventLocal
    except Exception:
        EventLocal = None
    try:
        from adminpanel.models import Event as EventAdmin
    except Exception:
        EventAdmin = None

    # Collect upcoming events
    if EventLocal:
        try:
            events.extend(list(EventLocal.objects.filter(date__gte=timezone.now())))
        except Exception:
            pass
    if EventAdmin and EventAdmin is not EventLocal:
        try:
            events.extend(list(EventAdmin.objects.filter(date__gte=timezone.now())))
        except Exception:
            pass

    # Sort by date ascending
    try:
        events.sort(key=lambda e: getattr(e, "date", None) or None)
    except Exception:
        pass

    # Keep only the latest 3 upcoming events
    events = events[:3]

    # Get registered events for the logged-in user
    registered_event_ids = []
    if request.user.is_authenticated:
        try:
            registered_event_ids = request.user.registered_events.values_list("id", flat=True)
        except Exception:
            registered_event_ids = []

    return render(request, "events/home.html", {
        "events": events,
        "registered_event_ids": registered_event_ids,
    })


def events_page(request):
    """Show events with active ones first, then expired. Include registered events for the user."""
    events = []
    now = timezone.now()

    # try to import Event models
    try:
        from events.models import Event as EventLocal
    except Exception:
        EventLocal = None
    try:
        from adminpanel.models import Event as EventAdmin
    except Exception:
        EventAdmin = None

    # collect events
    if EventLocal:
        try:
            events.extend(list(EventLocal.objects.all()))
        except Exception:
            pass
    if EventAdmin and EventAdmin is not EventLocal:
        try:
            events.extend(list(EventAdmin.objects.all()))
        except Exception:
            pass

    # separate active and expired
    active_events = [e for e in events if getattr(e, 'end_date', getattr(e, 'date', None)) and getattr(e, 'end_date', getattr(e, 'date', None)) >= now]
    expired_events = [e for e in events if getattr(e, 'end_date', getattr(e, 'date', None)) and getattr(e, 'end_date', getattr(e, 'date', None)) < now]

    # sort
    try:
        active_events.sort(key=lambda e: getattr(e, 'date', None))
        expired_events.sort(key=lambda e: getattr(e, 'date', None), reverse=True)
    except Exception:
        pass

    events = active_events + expired_events

    # registered events
    registered_event_ids = []
    if request.user.is_authenticated:
        try:
            registered_event_ids = request.user.registered_events.values_list("id", flat=True)
        except Exception:
            registered_event_ids = []

    return render(request, "events/events.html", {
        "events": events,
        "registered_event_ids": registered_event_ids,
    })


def event_detail(request, id):
    event = get_object_or_404(Event, id=id)
    return render(request, 'events/event_detail.html', {'event': event})


@login_required(login_url="/login/")
def register_event(request, event_id):
    """
    Registers a user for an event.
    Uses attendees ManyToMany relation instead of trying to decrement available_seats.
    """
    from events.models import Event as EventLocal
    try:
        event = EventLocal.objects.get(pk=event_id)
    except EventLocal.DoesNotExist:
        messages.error(request, "Event not found.")
        return redirect('events_page')

    # Check seat availability
    if event.available_seats > 0:
        if request.user not in event.attendees.all():
            event.attendees.add(request.user)
            messages.success(request, f"You have successfully registered for '{event.title}'!")
        else:
            messages.info(request, f"You are already registered for '{event.title}'.")
    else:
        messages.warning(request, "Sorry, the event is full.")

    return redirect('events_page')


# -------------------
# User Authentication
# -------------------
def register_page(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, "Account created successfully! Please login.")
        return redirect("login")

    return render(request, 'events/register.html')


def login_page(request):
    # If user already logged in, redirect accordingly
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("dashboard")   # adminpanel dashboard
        else:
            return redirect("events_page") # normal user page

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Authenticate user
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect based on user type
            if user.is_staff:
                return redirect("dashboard")  # admin/staff dashboard
            else:
                return redirect("events_page")  # normal user page
        else:
            messages.error(request, "Invalid username or password")

    # Render login page on GET or failed login
    return render(request, "events/login.html")


def logout_view(request):
    logout(request)
    return redirect('login')


# -------------------
# Dashboards
# -------------------
@login_required(login_url="/login/")
def dashboard(request):
    """Adminpanel dashboard - only for staff/admins"""
    if not request.user.is_staff:
        return redirect("events_page")  # normal users redirected

    events = Event.objects.all().order_by("date")
    return render(request, "adminpanel/dashboard.html", {"events": events})


@login_required(login_url="/login/")
def user_dashboard(request):
    """User’s personal dashboard"""
    registrations = request.user.events_registration.all() if hasattr(request.user, "events_registration") else []
    return render(request, "events/dashboard.html", {"registrations": registrations})


# -------------------
# Success Page
# -------------------
def success_view(request):
    return render(request, 'events/success.html')
