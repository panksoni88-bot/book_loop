from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from books.models import Book
from core.models import Notification
from .models import ExchangeRequest
from .forms import ExchangeRequestForm


# Show books available for exchange
@login_required
def exchange_list(request):

    books = Book.objects.filter(
        is_available=True
    ).exclude(seller=request.user)

    return render(request, 'exchanges/exchange_list.html', {
        'books': books
    })


# Show exchange request details
@login_required
def exchange_detail(request, exchange_id):

    exchange = get_object_or_404(
        ExchangeRequest,
        id=exchange_id
    )

    if request.user != exchange.requester and request.user != exchange.receiver:
        messages.error(request, "You are not allowed to view this request.")
        return redirect('my_exchanges')

    return render(request, 'exchanges/exchange_detail.html', {
        'exchange': exchange
    })


# Send an exchange request
@login_required
def send_request(request, book_id):

    requested_book = get_object_or_404(
        Book,
        id=book_id,
        is_available=True
    )

    if requested_book.seller == request.user:
        messages.error(request, "You cannot exchange your own book.")
        return redirect('book_list')

    if request.method == 'POST':
        form = ExchangeRequestForm(request.POST, user=request.user)

        if form.is_valid():
            exchange = form.save(commit=False)

            offered_book = exchange.offered_book

            if offered_book.id == requested_book.id:
                form.add_error(
                    'offered_book',
                    "You cannot offer the same book."
                )
            else:
                # Prevent duplicate active requests for the same book pair
                duplicate = ExchangeRequest.objects.filter(
                    status__in=['Pending', 'Accepted'],
                    requested_book=requested_book,
                    offered_book=offered_book
                ).exists()

                if duplicate:
                    form.add_error(
                        'offered_book',
                        "An active exchange request already exists for this book pair."
                    )
                else:
                    exchange.requester = request.user
                    exchange.receiver = requested_book.seller
                    exchange.requested_book = requested_book
                    exchange.save()

                    # Notify the book owner about the exchange request
                    Notification.objects.create(
                        user=exchange.receiver,
                        message=f'{request.user.username} sent you an exchange request for "{requested_book.title}".',
                        link=f'/exchanges/{exchange.id}/'
                    )

                    messages.success(
                        request,
                        "Exchange request sent successfully!"
                    )
                    return redirect('my_exchanges')

    else:
        form = ExchangeRequestForm(user=request.user)

    return render(request, 'exchanges/send_request.html', {
        'form': form,
        'book': requested_book
    })


# Receiver accepts or rejects a pending exchange request
@login_required
def respond_exchange(request, exchange_id, action):

    exchange = get_object_or_404(
        ExchangeRequest,
        id=exchange_id
    )

    if exchange.receiver != request.user:
        messages.error(request, "Only the book owner can respond to this request.")
        return redirect('my_exchanges')

    if exchange.status != 'Pending':
        messages.error(request, "This request has already been answered.")
        return redirect('exchange_detail', exchange_id=exchange.id)

    if request.method != 'POST':
        return redirect('exchange_detail', exchange_id=exchange.id)

    if action == 'accept':
        exchange.status = 'Accepted'
    elif action == 'reject':
        exchange.status = 'Rejected'
    else:
        return redirect('exchange_detail', exchange_id=exchange.id)

    exchange.save(update_fields=['status'])

    # Notify the requester about the response
    Notification.objects.create(
        user=exchange.requester,
        message=f'Your exchange request #{exchange.id} was {exchange.status.lower()}.',
        link=f'/exchanges/{exchange.id}/'
    )

    messages.success(request, f"Exchange request {exchange.status.lower()}.")
    return redirect('exchange_detail', exchange_id=exchange.id)


# Either participant confirms they completed the exchange.
# Status becomes Completed only when BOTH have confirmed.
@login_required
def confirm_exchange(request, exchange_id):

    if request.method != 'POST':
        return redirect('exchange_detail', exchange_id=exchange_id)

    with transaction.atomic():
        exchange = ExchangeRequest.objects.select_for_update().get(
            id=exchange_id
        )

        if request.user not in (exchange.requester, exchange.receiver):
            messages.error(request, "You are not part of this exchange.")
            return redirect('my_exchanges')

        if exchange.status != 'Accepted':
            messages.error(request, "Only accepted exchanges can be confirmed.")
            return redirect('exchange_detail', exchange_id=exchange.id)

        if request.user == exchange.requester:
            if exchange.requester_confirmed:
                messages.info(request, "You have already confirmed this exchange.")
                return redirect('exchange_detail', exchange_id=exchange.id)
            exchange.requester_confirmed = True
        else:
            if exchange.receiver_confirmed:
                messages.info(request, "You have already confirmed this exchange.")
                return redirect('exchange_detail', exchange_id=exchange.id)
            exchange.receiver_confirmed = True

        # Both confirmed -> mark completed
        if exchange.requester_confirmed and exchange.receiver_confirmed:
            exchange.status = 'Completed'
            exchange.save(update_fields=[
                'requester_confirmed', 'receiver_confirmed', 'status'
            ])

            for user in (exchange.requester, exchange.receiver):
                Notification.objects.create(
                    user=user,
                    message=f'Exchange #{exchange.id} is now completed. Happy reading!',
                    link=f'/exchanges/{exchange.id}/'
                )
            messages.success(request, "Exchange marked as completed!")
        else:
            exchange.save(update_fields=[
                'requester_confirmed', 'receiver_confirmed'
            ])
            other = exchange.receiver if request.user == exchange.requester else exchange.requester
            Notification.objects.create(
                user=other,
                message=f'{request.user.username} confirmed the exchange. Waiting for the other confirmation.',
                link=f'/exchanges/{exchange.id}/'
            )
            messages.success(request, "Confirmation recorded. Waiting for the other user.")

    return redirect('exchange_detail', exchange_id=exchange.id)


# Show sent and received exchange requests
@login_required
def my_exchanges(request):

    exchanges = ExchangeRequest.objects.filter(
        Q(requester=request.user) |
        Q(receiver=request.user)
    ).order_by('-created_at')

    return render(request, 'exchanges/my_exchanges.html', {
        'exchanges': exchanges
    })