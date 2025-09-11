"""from django.shortcuts import render

# Create your views here.

def contact(request):
    return render(request, 'contact/contact.html')"""

from django.shortcuts import render, redirect
from .models import ContactMessage
from django.contrib import messages

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        if name and email and message:
            ContactMessage.objects.create(name=name, email=email, message=message)
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')  # redirect to same page after submission
        else:
            messages.error(request, "Please fill all fields.")

    return render(request, 'contact/contact.html')
