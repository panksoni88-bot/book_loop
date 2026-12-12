import os, django, traceback
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookloop.settings')
django.setup()
from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')
from django.test.utils import setup_test_environment
setup_test_environment()
from django.test import Client
from django.contrib.auth.models import User
from books.models import Book
from core.models import Notification

passed = failed = 0

def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print("PASS:", name)
    else:
        failed += 1
        print("FAIL:", name)

seller = User.objects.first()
other = User.objects.filter(is_superuser=False).exclude(pk=seller.pk).first()
book = Book.objects.filter(seller=seller, is_available=True).first()

Notification.objects.all().delete()

c_s = Client(); c_s.force_login(seller)
c_o = Client(); c_o.force_login(other)

# 1. order placed -> seller notified
r = c_o.post(f'/orders/checkout/{book.id}/', {'delivery_address': '12 Test St, Delhi'})
seller_n = Notification.objects.filter(user=seller)
check("order placed notifies seller", seller_n.count() == 1)
check("order notif links to order", '/orders/order/' in seller_n.first().link)

# order tracking via test client - find order
from orders.models import Order
order = Order.objects.filter(buyer=other).order_by('-id').first()

# 2. order status change -> buyer notified
c_s.post(f'/orders/order/{order.id}/update-status/', {'status': 'Confirmed'})
buyer_n = Notification.objects.filter(user=other)
check("status change notifies buyer", any('status' in n.message.lower() for n in buyer_n))

# 3. message -> recipient notified
r = c_o.post(f'/messaging/{seller.id}/', {'message': 'hi seller'})
check("message notifies recipient", Notification.objects.filter(user=seller, message__contains='message').exists())

# 4. exchange request -> receiver notified
# (book was just bought, so use another available book)
exch_book = Book.objects.filter(seller=seller, is_available=True).exclude(id=book.id).first()
own_book = Book.objects.filter(seller=other, is_available=True).first()
# other sends exchange request for seller's book, offering own_book
r = c_o.post(f'/exchanges/send/{exch_book.id}/', {'offered_book': own_book.id} if own_book else {})
# may fail if own_book None; check count grew
from exchanges.models import ExchangeRequest
ex = ExchangeRequest.objects.filter(receiver=seller).order_by('-id').first()
check("exchange request created", ex is not None and ex.requested_book_id == exch_book.id)
if ex:
    check("exchange request notifies receiver", Notification.objects.filter(user=seller, message__contains='exchange').exists())

    # 5. accept -> requester notified
    r = c_s.post(f'/exchanges/{ex.id}/respond/accept/')
    ex.refresh_from_db()
    check("exchange accepted status", ex.status == 'Accepted')
    check("accept notifies requester", Notification.objects.filter(user=other, message__contains='accepted').exists())

# privacy: other's notifications page shows only theirs
r = c_o.get('/notifications/')
check("notifications page 200", r.status_code == 200)
notif_objs = list(r.context['notifications'])
check("notifications are private", all(n.user == other for n in notif_objs))

# open notification marks read + redirects
n = Notification.objects.filter(user=other, is_read=False).first()
if n:
    r = c_o.get(f'/notifications/{n.id}/open/')
    n.refresh_from_db()
    check("open marks read", n.is_read is True)
    check("open redirects to link", r.status_code == 302 and r.url.startswith('/'))
    # user B cannot open user A's notification
    n2 = Notification.objects.filter(user=seller).first()
    if n2:
        r = c_o.get(f'/notifications/{n2.id}/open/')
        check("cannot open others' notification", r.status_code == 404)

# mark all read
c_o.post('/notifications/mark-all/')
check("mark all read", not Notification.objects.filter(user=other, is_read=False).exists())

# anonymous blocked
c_anon = Client()
r = c_anon.get('/notifications/')
check("anon redirected to login", r.status_code == 302 and 'login' in r.url)

# nav badge present
r = c_s.get('/books/')
check("nav bell on page", b'notif-bell' in r.content)

Notification.objects.all().delete()
print(f"\n{passed} passed, {failed} failed")
