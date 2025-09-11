from django.urls import path
from . import views
#from django.contrib.auth.views import LogoutView
from django.conf import settings

urlpatterns = [
    # Home & Static Pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('events/', views.events_page, name='events'),
    path("", views.events_page, name="events_page"),
    path('contact/', views.contact, name='contact'),


    # User Auth
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_page, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    # Event actions
    path('success/', views.success_view, name='success_view'),
    path('event/<int:id>/', views.event_detail, name='event_detail'),
    path('event/<int:event_id>/register/', views.register_event, name='register_event'),
    #path('event/register/<int:id>/', views.register_event, name='register_event'),
]


