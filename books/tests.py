from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Book


class BooksTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123'
        )

        self.book = Book.objects.create(
            seller=self.user,
            title='Python Basics',
            author='John Smith',
            category='Programming',
            description='A beginner-friendly Python book.',
            condition='Good',
            price=300,
            location='Indore'
        )

    def test_book_list_page(self):
        response = self.client.get(reverse('book_list'))
        self.assertEqual(response.status_code, 200)

    def test_book_detail_page(self):
        response = self.client.get(
            reverse('book_detail', args=[self.book.id])
        )
        self.assertEqual(response.status_code, 200)

    def test_add_book_requires_login(self):
        response = self.client.get(reverse('add_book'))
        self.assertEqual(response.status_code, 302)

    def test_my_books_requires_login(self):
        response = self.client.get(reverse('my_books'))
        self.assertEqual(response.status_code, 302)