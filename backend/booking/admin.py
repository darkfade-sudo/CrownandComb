from django.contrib import admin
from .models import SiteInfo, OpeningHour, Service, Stylist, Appointment

@admin.register(SiteInfo)
class SiteInfoAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'currency', 'buffer_minutes')

@admin.register(OpeningHour)
class OpeningHourAdmin(admin.ModelAdmin):
    list_display = ('weekday', 'opens', 'closes', 'closed')
    ordering = ('weekday',)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'duration', 'price', 'active', 'position')
    list_filter = ('category', 'active')
    search_fields = ('name', 'category')

@admin.register(Stylist)
class StylistAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'active', 'off_days')
    list_filter = ('active',)
    search_fields = ('name', 'role')
    filter_horizontal = ('services',)

def make_completed(modeladmin, request, queryset):
    queryset.update(status='completed')
make_completed.short_description = "Mark selected appointments as completed"

def make_cancelled(modeladmin, request, queryset):
    queryset.update(status='cancelled')
make_cancelled.short_description = "Mark selected appointments as cancelled"

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'customer_name', 'phone', 'appt_date', 'start_time', 'stylist', 'status', 'total_price')
    list_filter = ('appt_date', 'status', 'stylist')
    search_fields = ('code', 'customer_name', 'phone', 'email')
    filter_horizontal = ('services',)
    actions = [make_completed, make_cancelled]
