from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from books.models import Book
from .models import Order


class OrdersTests(TestCase):

    def setUp(self):
        self.buyer = User.objects.create_user(
            username='buyer',
            password='testpassword123'
        )

        self.seller = User.objects.create_user(
            username='seller',
            password='testpassword123'
        )

        self.book = Book.objects.create(
            seller=self.seller,
            title='Python Basics',
            author='John Smith',
            category='Programming',
            description='A beginner-friendly book.',
            condition='Good',
            price=300,
            location='Indore'
        )

    def test_checkout_requires_login(self):
        response = self.client.get(
            reverse('checkout', args=[self.book.id])
        )
        self.assertEqual(response.status_code, 302)

    def test_my_orders_requires_login(self):
        response = self.client.get(reverse('my_orders'))
        self.assertEqual(response.status_code, 302)

    def test_buyer_can_view_my_orders(self):
        self.client.login(
            username='buyer',
            password='testpassword123'
        )

        response = self.client.get(reverse('my_orders'))
        self.assertEqual(response.status_code, 200)