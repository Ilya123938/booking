from django.contrib import admin
from .models import Event, Ticket
# Register your models here.
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_date', 'available_tickets', 'price']
    list_filter = ['event_date', 'price']
    search_fields = ['title', 'location']
    date_hierarchy = 'event_date'
    readonly_fields = ['created_at']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'quantity', 'status', 'payment_status', 'transaction_id', 'total_cost', 'booking_date']
    list_filter = ['status', 'payment_status', 'booking_date']
    search_fields = ['user__username', 'event__title', 'transaction_id']
    readonly_fields = ['total_cost', 'booking_date', 'transaction_id']

    def total_cost(self, obj):
        return f"${obj.total_cost}"
    total_cost.short_description = "Total Cost"
