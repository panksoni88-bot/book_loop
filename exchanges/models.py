from django.db import models
from django.contrib.auth.models import User
from books.models import Book


class ExchangeRequest(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    requester = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_exchange_requests'
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_exchange_requests'
    )

    requested_book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='exchange_requests'
    )

    offered_book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='offered_in_exchanges'
    )

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    # Both sides must confirm before an Accepted exchange becomes Completed
    requester_confirmed = models.BooleanField(default=False)
    receiver_confirmed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Exchange #{self.id} - {self.requested_book.title}"