import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Customer, ResetPassword


class ResetPasswordModelTests(TestCase):
    def test_reset_token_expires_after_one_hour(self):
        user = User.objects.create_user(
            username="user@example.com",
            email="user@example.com",
            password="Password123",
        )
        token = ResetPassword.objects.create(user=user)
        token.created_at = timezone.now() - datetime.timedelta(hours=2)
        token.save(update_fields=["created_at"])

        self.assertFalse(token.is_valid())


class CustomerFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="old@example.com",
            email="old@example.com",
            password="Password123",
            first_name="Old",
            last_name="Name",
        )
        self.customer = Customer.objects.create(
            user=self.user,
            verification_status=True,
        )

    def test_update_profile_keeps_username_in_sync_with_email_login(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("customers:update_profile"),
            {
                "first_name": "New",
                "last_name": "Name",
                "email": "new@example.com",
            },
        )

        self.assertRedirects(response, reverse("customers:profile"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "new@example.com")
        self.assertEqual(self.user.username, "new@example.com")

    def test_cancel_order_get_uses_customers_history_route(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("customers:cancel_order", args=[999]))

        self.assertRedirects(response, reverse("customers:order_history"))
