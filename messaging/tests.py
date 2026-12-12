from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Message


class MessagingTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='buyer',
            password='testpassword123'
        )

        self.user2 = User.objects.create_user(
            username='seller',
            password='testpassword123'
        )

    def test_chat_requires_login(self):
        response = self.client.get(
            reverse('chat', args=[self.user2.id])
        )
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_open_chat(self):
        self.client.login(
            username='buyer',
            password='testpassword123'
        )

        response = self.client.get(
            reverse('chat', args=[self.user2.id])
        )
        self.assertEqual(response.status_code, 200)

    def test_user_can_send_message(self):
        self.client.login(
            username='buyer',
            password='testpassword123'
        )

        self.client.post(
            reverse('chat', args=[self.user2.id]),
            {'message': 'Hello!'}
        )

        self.assertEqual(Message.objects.count(), 1)