from django.urls import path
from . import views

urlpatterns = [
    path('site/', views.site_view, name='site'),
    path('services/', views.services_view, name='services'),
    path('stylists/', views.stylists_view, name='stylists'),
    path('availability/', views.availability_view, name='availability'),
    path('appointments/', views.appointments_create_view, name='appointments-create'),
    path('appointments/<str:code>/', views.appointment_detail_view, name='appointment-detail'),
    path('appointments/<str:code>/cancel/', views.appointment_cancel_view, name='appointment-cancel'),
    path('next-free/', views.next_free_view, name='next-free'),
]
