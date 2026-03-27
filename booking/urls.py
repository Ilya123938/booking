from django.urls import path
from .import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'accounts'

urlpatterns = [
    path('register/',views.register,name='register'),
    path('login/',views.my_login,name='login'),
    path('event/',views.event,name='event'),
    path('event_detail/<int:id>/',views.event_detail,name='event_detail'),
    path('delete_event/<int:id>/',views.delete_event,name='delete_event'),
    path('book_ticket/<int:id>/',views.book_ticket,name='book_ticket'),
    path('event_search/',views.event_search,name='event_search'),
    path('create_event/',views.create_event,name='create_event'),
    path('my_tickets/',views.my_tickets,name='my_tickets'),
    path('cancel_ticket/<int:id>/',views.cancel_ticket, name='cancel_ticket'),
    path('logout/',views.log_out,name='logout'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-cancel/', views.payment_cancel, name='payment_cancel'),
]+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
