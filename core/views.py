from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count
from books.models import Book
from orders.models import Order
from exchanges.models import ExchangeRequest
from .models import Notification
from books.models import Book


# Home page
def home(request):
    featured_books = Book.objects.filter(
        is_available=True
    ).order_by('-created_at')[:6]

    return render(request, 'core/home.html', {
        'featured_books': featured_books
    })


# About page
def about(request):
    return render(request, 'core/about.html')


# Contact page
def contact(request):
    return render(request, 'core/contact.html')


# Sustainability impact dashboard - real stats from orders & exchanges
def sustainability_dashboard(request):

    # Purchases count as reused only once the order is Delivered/Completed
    delivered_orders = Order.objects.filter(
        status__in=['Delivered', 'Completed']
    )
    completed_purchases = delivered_orders.count()

    # Exchanges count as reused only when BOTH users confirmed (status Completed)
    completed_exchanges = ExchangeRequest.objects.filter(status='Completed')
    exchange_count = completed_exchanges.count()

    # Each exchange reuses TWO books (requested + offered)
    exchange_books = exchange_count * 2

    # Unique books that got a second life (no double-counting)
    book_ids = set(
        delivered_orders.values_list('book_id', flat=True)
    ) | set(
        completed_exchanges.values_list('requested_book_id', flat=True)
    ) | set(
        completed_exchanges.values_list('offered_book_id', flat=True)
    )
    books_reused = len(book_ids)

    stats = {
        'books_reused': books_reused,
        'completed_purchases': completed_purchases,
        'completed_exchanges': exchange_count,
        'total_reused': completed_purchases + exchange_books,
    }

    stats['chart_max'] = max(completed_purchases, exchange_count, 1)

    return render(request, 'core/sustainability.html', {
        'stats': stats,
    })


# Admin dashboard - staff/superusers only
@login_required
def admin_dashboard(request):

    if not request.user.is_staff:
        messages.error(request, "You do not have permission to view the admin dashboard.")
        return redirect('home')

    stats = {
        'total_users': User.objects.count(),
        'total_books': Book.objects.count(),
        'available_books': Book.objects.filter(is_available=True).count(),
        'unavailable_books': Book.objects.filter(is_available=False).count(),
        'total_orders': Order.objects.count(),
        'pending_orders': Order.objects.filter(status='Pending').count(),
        'completed_orders': Order.objects.filter(status__in=['Delivered', 'Completed']).count(),
        'total_exchanges': ExchangeRequest.objects.count(),
        'pending_exchanges': ExchangeRequest.objects.filter(status='Pending').count(),
        'accepted_exchanges': ExchangeRequest.objects.filter(status='Accepted').count(),
        'rejected_exchanges': ExchangeRequest.objects.filter(status='Rejected').count(),
        'completed_exchanges': ExchangeRequest.objects.filter(status='Completed').count(),
    }

    # A finished deal = delivered/completed order OR completed exchange
    stats['completed_transactions'] = (
        stats['completed_orders'] + stats['completed_exchanges']
    )

    recent_users = User.objects.order_by('-date_joined')[:5]
    recent_orders = Order.objects.select_related('buyer', 'seller', 'book').order_by('-order_date')[:5]
    recent_exchanges = ExchangeRequest.objects.select_related('requester', 'receiver', 'requested_book').order_by('-created_at')[:5]

    return render(request, 'core/admin_dashboard.html', {
        'stats': stats,
        'recent_users': recent_users,
        'recent_orders': recent_orders,
        'recent_exchanges': recent_exchanges,
    })


# All notifications for the logged-in user
@login_required
def notifications_list(request):
    notifications = request.user.notifications.all()[:100]

    return render(request, 'core/notifications.html', {
        'notifications': notifications
    })


# Open a notification: mark it read, then go to the linked page
@login_required
def open_notification(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    # Only allow internal links
    if notification.link.startswith('/'):
        return redirect(notification.link)
    return redirect('home')


# Mark every notification as read
@login_required
def mark_all_read(request):
    if request.method == 'POST':
        request.user.notifications.filter(is_read=False).update(is_read=True)
        messages.success(request, "All notifications marked as read.")

    return redirect('notifications')
