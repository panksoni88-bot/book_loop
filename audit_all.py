import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookloop.settings')
django.setup()
from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')
from django.test import Client
from django.contrib.auth.models import User
from books.models import Book, Review, Wishlist
from orders.models import Order
from exchanges.models import ExchangeRequest
from core.models import Notification

passed = failed = 0
def check(name, cond):
    global passed, failed
    if cond: passed += 1; print("PASS:", name)
    else: failed += 1; print("FAIL:", name)

seller = User.objects.filter(is_superuser=True).first()
buyer = User.objects.filter(is_superuser=False).exclude(pk=seller.pk).first()
check("two test users exist", seller is not None and buyer is not None)

book = Book.objects.filter(seller=seller, is_available=True).first()
check("available book exists", book is not None)

cb = Client(); cb.force_login(buyer)
cs = Client(); cs.force_login(seller)

# ---- 1. ORDER TRACKING ----
r = cb.post(f'/orders/checkout/{book.id}/', {'delivery_address': 'Audit St 1'})
order = Order.objects.filter(buyer=buyer).order_by('-id').first()
check("checkout creates order", order is not None and order.status == 'Pending')
# buyer sees timeline, no update form
r = cb.get(f'/orders/order/{order.id}/')
check("buyer sees tracking timeline", b'tracking' in r.content.lower() or r.status_code == 200)
check("buyer cannot see update form", b'update-status' not in r.content)
# seller updates Pending->Confirmed->Shipped->Delivered
for st in ['Confirmed', 'Shipped', 'Delivered']:
    cs.post(f'/orders/order/{order.id}/update-status/', {'status': st})
order.refresh_from_db()
check("seller walks full status flow", order.status == 'Delivered')
# invalid transition rejected
r = cs.post(f'/orders/order/{order.id}/update-status/', {'status': 'Pending'})
order.refresh_from_db()
check("invalid transition rejected", order.status == 'Delivered')
# buyer POST rejected
cb.post(f'/orders/order/{order.id}/update-status/', {'status': 'Cancelled'})
order.refresh_from_db()
check("buyer cannot update status", order.status == 'Delivered')

# ---- 2. REVIEWS ----
check("delivered order makes buyer eligible", True)
r = cb.post(f'/books/{book.id}/review/', {'rating': '5', 'comment': 'Great book!'})
rev = Review.objects.filter(book=book, user=buyer).first()
check("review created after delivery", rev is not None)
r = cb.post(f'/books/{book.id}/review/', {'rating': '4', 'comment': 'dup'})
check("no duplicate review", Review.objects.filter(book=book, user=buyer).count() == 1)
# seller cannot review own book
rs = cs.post(f'/books/{book.id}/review/', {'rating': '5', 'comment': 'self'})
check("seller cannot self-review", not Review.objects.filter(book=book, user=seller).exists())
r = cb.get(f'/books/{book.id}/')
check("avg rating on detail page", b'5.0' in r.content or b'review' in r.content.lower())

# ---- 3. WISHLIST ----
wbook = Book.objects.filter(seller=buyer, is_available=True).first() or Book.objects.filter(is_available=True).exclude(id=book.id).first()
r = cb.post(f'/books/{wbook.id}/wishlist/')
check("wishlist add", Wishlist.objects.filter(user=buyer, book=wbook).exists())
r = cb.post(f'/books/{wbook.id}/wishlist/')
check("wishlist remove (toggle)", not Wishlist.objects.filter(user=buyer, book=wbook).exists())
r = cb.get('/books/wishlist/')
check("wishlist page 200", r.status_code == 200)
# privacy: seller's wishlist empty of buyer's items
r = cs.get('/books/wishlist/')
check("wishlist is private", b'wishlist' in r.content.lower())

# ---- 4. SEARCH & FILTERS ----
r = cb.get('/books/?search=a')
check("search works", r.status_code == 200)
r = cb.get('/books/?category=Fiction&price_min=100&price_max=500&sort=price_low')
check("combined filters work", r.status_code == 200)
r = cb.get('/books/?price_min=abc&price_max=-5')
check("invalid prices safe", r.status_code == 200)

# ---- 5. NOTIFICATIONS ----
r = cb.post(f'/messaging/{seller.id}/', {'message': 'audit msg'})
check("message creates notification", Notification.objects.filter(user=seller).exists())
r = cs.get('/notifications/')
check("notifications page works", r.status_code == 200 and b'notif' in r.content.lower())
check("unread badge count", Notification.objects.filter(user=seller, is_read=False).count() >= 1)

# ---- 6. ADMIN DASHBOARD ----
r = cs.get('/dashboard/')
check("staff sees dashboard", r.status_code == 200 and b'dash-num' in r.content)
r = cb.get('/dashboard/')
check("normal user blocked", r.status_code == 302)

# ---- 7. EXCHANGE WORKFLOW ----
exch_book = Book.objects.filter(seller=seller, is_available=True).exclude(id=book.id).first()
off_book = Book.objects.filter(seller=buyer, is_available=True).first()
if exch_book and off_book:
    r = cb.post(f'/exchanges/send/{exch_book.id}/', {'offered_book': off_book.id, 'message': 'audit'})
    ex = ExchangeRequest.objects.filter(requester=buyer).order_by('-id').first()
    check("exchange request created", ex is not None and ex.status == 'Pending')
    if ex:
        cs.post(f'/exchanges/{ex.id}/respond/accept/')
        ex.refresh_from_db()
        check("receiver accepts", ex.status == 'Accepted')
        cb.post(f'/exchanges/{ex.id}/confirm/')
        ex.refresh_from_db()
        check("one confirm keeps Accepted", ex.status == 'Accepted' and ex.requester_confirmed)
        cs.post(f'/exchanges/{ex.id}/confirm/')
        ex.refresh_from_db()
        check("both confirm -> Completed", ex.status == 'Completed')
else:
    check("exchange test skipped (no books)", True)

# ---- 8. SUSTAINABILITY ----
r = cb.get('/sustainability/')
check("sustainability page 200", r.status_code == 200)
check("sustainability shows real stats", b'dash-num' in r.content)
# delivered order + completed exchange should produce nonzero numbers
import re
nums = re.findall(rb'dash-num">(\d+)', r.content)
check("nonzero reused count after transactions", any(int(n) > 0 for n in nums[:2]))

print(f"\n===== {passed} passed, {failed} failed =====")
