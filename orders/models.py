from django.db import models
from django.contrib.auth.models import User
from books.models import Book


class Order(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='my_orders'
    )

    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_orders'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )

    order_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    total_price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    delivery_address = models.TextField()

    def __str__(self):
        return f"Order #{self.id} - {self.book.title}"