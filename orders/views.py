from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from books.models import Book
from core.models import Notification
from .models import Order


# Canonical order flow: Pending -> Confirmed -> Shipped -> Delivered
# 'Completed' and 'Cancelled' are kept for backward compatibility
# with records created before this tracking system existed.
STATUS_FLOW = ['Pending', 'Confirmed', 'Shipped', 'Delivered']

# Allowed next statuses per current status.
# Sellers cannot skip steps (e.g. Pending -> Shipped is rejected).
STATUS_TRANSITIONS = {
    'Pending': ['Confirmed', 'Cancelled'],
    'Confirmed': ['Shipped', 'Cancelled'],
    'Shipped': ['Delivered'],
    'Delivered': [],
    'Completed': [],
    'Cancelled': [],
}


def tracking_steps(status):
    """Build the visual timeline states for the order detail page."""
    if status == 'Completed':
        # Legacy orders that reached Completed count as fully delivered
        return [{'label': s, 'state': 'done'} for s in STATUS_FLOW]

    if status == 'Cancelled':
        return [{'label': s, 'state': 'pending'} for s in STATUS_FLOW]

    current_index = STATUS_FLOW.index(status) if status in STATUS_FLOW else -1
    steps = []
    for i, label in enumerate(STATUS_FLOW):
        if i < current_index:
            state = 'done'
        elif i == current_index:
            state = 'current'
        else:
            state = 'pending'
        steps.append({'label': label, 'state': state})
    return steps


# Checkout page and place order
@login_required
def checkout(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    if book.seller == request.user:
        messages.error(request, "You cannot buy your own book.")
        return redirect('book_detail', book_id=book.id)

    if not book.is_available:
        messages.error(request, "This book is no longer available.")
        return redirect('book_list')

    if request.method == 'POST':
        address = request.POST.get('delivery_address', '').strip()

        if not address:
            messages.error(request, "Please enter your delivery address.")
            return render(request, 'orders/checkout.html', {
                'book': book
            })

        with transaction.atomic():
            book = Book.objects.select_for_update().get(id=book_id)

            if not book.is_available:
                messages.error(request, "This book is no longer available.")
                return redirect('book_list')

            order = Order.objects.create(
                buyer=request.user,
                seller=book.seller,
                book=book,
                total_price=book.price,
                delivery_address=address
            )

            # Notify the seller about the new order
            Notification.objects.create(
                user=book.seller,
                message=f'New order for "{book.title}" from {request.user.username}.',
                link=f'/orders/order/{order.id}/'
            )

            book.is_available = False
            book.save()

        messages.success(request, "Your order has been placed successfully!")
        return redirect('my_orders')

    return render(request, 'orders/checkout.html', {
        'book': book
    })


# Show buyer's and seller's orders
@login_required
def my_orders(request):

    orders = Order.objects.filter(
        Q(buyer=request.user) | Q(seller=request.user)
    ).order_by('-order_date')

    return render(request, 'orders/my_orders.html', {
        'orders': orders
    })


# Show details of one order (with tracking timeline)
@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id
    )

    if request.user != order.buyer and request.user != order.seller:
        messages.error(request, "You are not allowed to view this order.")
        return redirect('my_orders')

    is_seller = request.user == order.seller
    next_statuses = STATUS_TRANSITIONS.get(order.status, []) if is_seller else []

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'is_seller': is_seller,
        'next_statuses': next_statuses,
        'tracking_steps': tracking_steps(order.status),
    })


# Seller updates the order status (POST only, validated transitions)
@login_required
def update_status(request, order_id):

    order = get_object_or_404(Order, id=order_id)

    # Only the seller associated with the order may update it
    if order.seller != request.user:
        messages.error(request, "Only the seller can update this order.")
        return redirect('my_orders')

    if request.method != 'POST':
        return redirect('order_detail', order_id=order.id)

    new_status = request.POST.get('status', '')
    allowed = STATUS_TRANSITIONS.get(order.status, [])

    if new_status not in allowed:
        messages.error(request, "Invalid status update.")
        return redirect('order_detail', order_id=order.id)

    order.status = new_status
    order.save(update_fields=['status'])

    # Notify the buyer about the status change
    Notification.objects.create(
        user=order.buyer,
        message=f'Your order #{order.id} status is now {new_status}.',
        link=f'/orders/order/{order.id}/'
    )

    messages.success(request, f"Order status updated to {new_status}.")
    return redirect('order_detail', order_id=order.id)
