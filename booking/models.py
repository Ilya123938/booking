from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Event(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='photo')
    location = models.CharField(max_length=500)
    tickets = models.PositiveIntegerField()
    available_tickets = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    event_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-event_date']

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=[('booked', 'Booked'), ('used', 'Used'), ('cancelled', 'Cancelled')], default='booked')
    payment_status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('paid', 'Paid'), ('failed', 'Failed')], default='pending')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    booking_date = models.DateTimeField(auto_now_add=True)

    @property
    def total_cost(self):
        return self.quantity * self.event.price

    def save(self, *args, **kwargs):
        if self.payment_status != 'pending' and self.event.available_tickets < self.quantity:
            raise ValueError("Not enough available tickets")
        super().save(*args, **kwargs)
