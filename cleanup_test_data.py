import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookloop.settings')
django.setup()
from datetime import timedelta
from django.utils import timezone
from orders.models import Order
from exchanges.models import ExchangeRequest
from messaging.models import Message
from core.models import Notification
from books.models import Book

cutoff = timezone.now() - timedelta(hours=2)

# Remove objects created by the notification test runs
n_orders = Order.objects.filter(order_date__gte=cutoff).delete()[0]
n_ex = ExchangeRequest.objects.filter(created_at__gte=cutoff).delete()[0]
n_msg = Message.objects.filter(sent_at__gte=cutoff).delete()[0]
n_notif = Notification.objects.all().delete()[0]

# Restore availability for books with no remaining active order
active = Order.objects.filter(status__in=['Pending', 'Confirmed', 'Shipped']).values_list('book_id', flat=True)
restored = Book.objects.filter(is_available=False).exclude(id__in=active).update(is_available=True)

print(f"deleted: {n_orders} orders, {n_ex} exchanges, {n_msg} messages, {n_notif} notifications")
print(f"books restored to available: {restored}")
