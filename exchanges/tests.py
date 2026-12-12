from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from books.models import Book
from .models import ExchangeRequest


class ExchangeTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='buyer',
            password='testpassword123'
        )

        self.user2 = User.objects.create_user(
            username='seller',
            password='testpassword123'
        )

        self.requested_book = Book.objects.create(
            seller=self.user2,
            title='Python Basics',
            author='John Smith',
            category='Programming',
            description='Python beginner book.',
            condition='Good',
            price=300,
            location='Indore'
        )

        self.offered_book = Book.objects.create(
            seller=self.user1,
            title='Java Basics',
            author='David Smith',
            category='Programming',
            description='Java beginner book.',
            condition='Good',
            price=250,
            location='Indore'
        )

    def test_exchange_list_requires_login(self):
        response = self.client.get(reverse('exchange_list'))
        self.assertEqual(response.status_code, 302)

    def test_my_exchanges_requires_login(self):
        response = self.client.get(reverse('my_exchanges'))
        self.assertEqual(response.status_code, 302)

    def test_exchange_request_creation(self):
        self.client.login(
            username='buyer',
            password='testpassword123'
        )

        response = self.client.post(
            reverse('send_request', args=[self.requested_book.id]),
            {
                'offered_book': self.offered_book.id,
                'message': 'Would you like to exchange books?'
            }
        )

        self.assertEqual(ExchangeRequest.objects.count(), 1)