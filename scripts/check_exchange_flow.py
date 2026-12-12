import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookloop.settings')
django.setup()
from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')
from django.test import Client
from django.contrib.auth.models import User
from books.models import Book
from exchanges.models import ExchangeRequest

passed = failed = 0
def check(name, cond):
    global passed, failed
    if cond: passed += 1; print("PASS:", name)
    else: failed += 1; print("FAIL:", name)

seller = User.objects.filter(is_superuser=True).first() or User.objects.first()
requester = User.objects.filter(is_superuser=False).exclude(pk=seller.pk).first()

# clean old test exchanges
ExchangeRequest.objects.all().delete()

req_book = Book.objects.filter(seller=seller, is_available=True).first()
off_book = Book.objects.filter(seller=requester, is_available=True).first()

c_r = Client(); c_r.force_login(requester)   # requester
c_s = Client(); c_s.force_login(seller)       # receiver/book owner
outsider = User.objects.exclude(pk__in=[seller.pk, requester.pk]).first()
if not outsider:
    outsider = User.objects.create_user(username='tmp_outsider', password='x')
c_x = Client(); c_x.force_login(outsider)  # outsider

# 1. requester sends exchange request
if off_book:
    r = c_r.post(f'/exchanges/send/{req_book.id}/', {'offered_book': off_book.id, 'message': 'swap?'})
    ex = ExchangeRequest.objects.filter(requester=requester).order_by('-id').first()
else:
    ex = None
check("request created", ex is not None and ex.status == 'Pending')

if not ex:
    print("cannot continue - no exchange created"); raise SystemExit

# 2. requester cannot accept own request
r = c_r.post(f'/exchanges/{ex.id}/respond/accept/')
ex.refresh_from_db()
check("requester cannot accept", ex.status == 'Pending')

# 3. outsider cannot respond
r = c_x.post(f'/exchanges/{ex.id}/respond/accept/')
ex.refresh_from_db()
check("outsider cannot respond", ex.status == 'Pending')

# 4. duplicate active request blocked
if off_book:
    r = c_r.post(f'/exchanges/send/{req_book.id}/', {'offered_book': off_book.id, 'message': 'again'})
    check("duplicate blocked", ExchangeRequest.objects.filter(requested_book=req_book, offered_book=off_book, status__in=['Pending','Accepted']).count() == 1)

# 5. receiver accepts
r = c_s.post(f'/exchanges/{ex.id}/respond/accept/')
ex.refresh_from_db()
check("receiver accepts -> Accepted", ex.status == 'Accepted')

# 6. cannot re-respond after accepted
r = c_s.post(f'/exchanges/{ex.id}/respond/reject/')
ex.refresh_from_db()
check("no respond after accepted", ex.status == 'Accepted')

# 7. requester confirms -> still Accepted (waiting)
r = c_r.post(f'/exchanges/{ex.id}/confirm/')
ex.refresh_from_db()
check("requester confirm flag", ex.requester_confirmed is True and ex.status == 'Accepted')

# 8. receiver confirms -> Completed
r = c_s.post(f'/exchanges/{ex.id}/confirm/')
ex.refresh_from_db()
check("both confirm -> Completed", ex.status == 'Completed' and ex.receiver_confirmed is True)

# 9. outsider cannot confirm
ex2_status = ex.status
r = c_x.post(f'/exchanges/{ex.id}/confirm/')
check("outsider cannot confirm", ExchangeRequest.objects.get(id=ex.id).status == ex2_status)

# 10. cannot confirm non-accepted exchange (rejected path)
req_book2 = Book.objects.filter(seller=seller, is_available=True).exclude(id=req_book.id).first()
if req_book2 and off_book:
    r = c_r.post(f'/exchanges/send/{req_book2.id}/', {'offered_book': off_book.id, 'message': 'x'})
    ex2 = ExchangeRequest.objects.filter(requested_book=req_book2).order_by('-id').first()
    if ex2:
        c_s.post(f'/exchanges/{ex2.id}/respond/reject/')
        ex2.refresh_from_db()
        check("reject -> Rejected", ex2.status == 'Rejected')
        r = c_r.post(f'/exchanges/{ex2.id}/confirm/')
        ex2.refresh_from_db()
        check("cannot confirm rejected", ex2.status == 'Rejected' and not ex2.requester_confirmed)

# cleanup test exchanges
ExchangeRequest.objects.all().delete()
print(f"\n{passed} passed, {failed} failed")
