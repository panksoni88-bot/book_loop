from django.db import models
from django.contrib.auth.models import User


class Book(models.Model):

    CONDITION_CHOICES = [
        ('New', 'New'),
        ('Like New', 'Like New'),
        ('Good', 'Good'),
        ('Fair', 'Fair'),
    ]

    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='books'
    )

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=100)
    description = models.TextField()

    condition = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES
    )

    price = models.DecimalField(max_digits=8, decimal_places=2)
    location = models.CharField(max_length=150)

    book_image = models.ImageField(
        upload_to='book_images/',
        blank=True,
        null=True
    )

    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Review(models.Model):

    RATING_CHOICES = [
        (1, '1 star'),
        (2, '2 stars'),
        (3, '3 stars'),
        (4, '4 stars'),
        (5, '5 stars'),
    ]

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)

    review = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # One review per user per book
        constraints = [
            models.UniqueConstraint(
                fields=['book', 'user'],
                name='unique_review_per_book'
            )
        ]

    def star_string(self):
        return '★' * self.rating + '☆' * (5 - self.rating)

    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.rating}/5)"


class Wishlist(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist_items'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='wishlisted_by'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                name='unique_wishlist_per_book'
            )
        ]

    def __str__(self):
        return f"{self.user.username} -> {self.book.title}"