from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login, logout, authenticate
from django.db.models import Sum, F

from .forms import RegisterForm, EventForm, PaymentForm
from .models import Event, Ticket


# ------------------------
# Register
# ------------------------
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully")
            return redirect('accounts:login')
    else:
        form = RegisterForm()
    return render(request, 'account/register.html', {'form': form})


# ------------------------
# Login
# ------------------------
def my_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Login successful")
            return redirect('accounts:event')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'account/login.html')


# ------------------------
# Logout
# ------------------------
@login_required(login_url='accounts:login')
def log_out(request):
    logout(request)
    messages.info(request, "Logged out successfully")
    return redirect('accounts:login')


# ------------------------
# Events List
# ------------------------
def event(request):
    events = Event.objects.all().order_by('-event_date')
    return render(request, 'account/event.html', {'events': events})


# ------------------------
# Event Detail
# ------------------------
def event_detail(request, id):
    event = get_object_or_404(Event, id=id)
    return render(request, 'account/event_detail.html', {'event': event})


# ------------------------
# Delete Event (Admin)
# ------------------------
@staff_member_required
def delete_event(request, id):
    event_obj = get_object_or_404(Event, id=id)
    event_obj.delete()
    messages.success(request, "Event deleted successfully.")
    return redirect('accounts:event')


# ------------------------
# Event Search
# ------------------------
def event_search(request):
    query = request.GET.get('query', '')
    events = Event.objects.filter(title__icontains=query)[:10]
    return render(request, 'account/event_search.html', {'events': events, 'query': query})


# ------------------------
# Book Ticket (Test Mode)
# ------------------------
@login_required(login_url='accounts:login')
def book_ticket(request, id):
    event = get_object_or_404(Event, id=id)

    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']

            if quantity > event.available_tickets:
                messages.error(request, f"Only {event.available_tickets} tickets available.")
                return render(request, "account/book_ticket.html", {"event": event, "form": form})

            # احصل على التذكرة السابقة أو أنشئ جديدة
            ticket, created = Ticket.objects.get_or_create(
                user=request.user,
                event=event,
                defaults={'quantity': quantity}
            )
            if not created:
                ticket.quantity += quantity

            # خصم التذاكر من الحدث
            event.available_tickets -= quantity
            event.save()

            # محاكاة الدفع مباشرة
            ticket.payment_status = 'paid'
            ticket.status = 'booked'
            ticket.transaction_id = f"TEST_{ticket.id}"
            ticket.save()

            messages.success(request, f"Payment simulated! Ticket for {quantity} seats confirmed.")
            return redirect('accounts:payment_success')

        else:
            messages.error(request, "Invalid quantity.")
    else:
        form = PaymentForm(initial={'quantity': 1})

    return render(request, "account/book_ticket.html", {"event": event, "form": form})

from django.contrib.auth.decorators import login_required

@login_required
def cancel_ticket(request,id):

    ticket = get_object_or_404(Ticket,id=id, user=request.user)

    event = ticket.event

    # إعادة التذاكر إلى الحدث
    event.available_tickets += ticket.quantity
    event.save()

    # حذف التذكرة
    ticket.delete()

    return redirect('accounts:my_tickets')


# ------------------------
# Payment Success (Test Mode)
# ------------------------
@login_required(login_url='accounts:login')
def payment_success(request):
    ticket = Ticket.objects.filter(user=request.user, payment_status='paid').last()
    if ticket:
        return render(request, 'account/payment_success.html', {'ticket': ticket})
    messages.warning(request, "No ticket found for success page.")
    return redirect('accounts:event')


# ------------------------
# Payment Cancel (Test Mode)
# ------------------------
@login_required(login_url='accounts:login')
def payment_cancel(request):
    messages.warning(request, "Payment cancelled. Booking not confirmed.")
    return redirect('accounts:event')


# ------------------------
# Create Event
# ------------------------
@login_required(login_url='accounts:login')
def create_event(request):
    if not request.user.is_staff:
        messages.error(request, "Only staff can create events.")
        return redirect('accounts:event')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.available_tickets = event.tickets
            event.save()
            messages.success(request, "Event created successfully.")
            return redirect('accounts:event')
    else:
        form = EventForm()

    return render(request, 'account/create_event.html', {'form': form})


# ------------------------
# My Tickets
# ------------------------
@login_required(login_url='accounts:login')
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).select_related('event')
    paid_tickets = tickets.filter(payment_status='paid')
    total_spent = paid_tickets.aggregate(total=Sum(F('quantity') * F('event__price')))['total'] or 0
    return render(request, 'account/my_tickets.html', {
        'tickets': tickets,
        'paid_tickets': paid_tickets,
        'total_spent': total_spent
    })