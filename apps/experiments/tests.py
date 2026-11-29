import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase


class CreateRenderAdminCommandTests(TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "CREATE_RENDER_ADMIN": "true",
                "RENDER_ADMIN_USERNAME": "renderadmin",
                "RENDER_ADMIN_EMAIL": "admin@example.com",
                "RENDER_ADMIN_PASSWORD": "A-strong-test-password-934!",
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_creates_staff_superuser_from_environment(self):
        call_command("create_render_admin")

        user = get_user_model().objects.get(username="renderadmin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("A-strong-test-password-934!"))

    def test_existing_superuser_is_not_modified(self):
        User = get_user_model()
        user = User.objects.create_superuser(
            username="renderadmin",
            email="admin@example.com",
            password="Original-password-934!",
        )

        call_command("create_render_admin")

        user.refresh_from_db()
        self.assertTrue(user.check_password("Original-password-934!"))

    def test_existing_superuser_password_changes_only_with_reset_flag(self):
        User = get_user_model()
        user = User.objects.create_superuser(
            username="renderadmin",
            email="admin@example.com",
            password="Original-password-934!",
        )

        with patch.dict(os.environ, {"RESET_RENDER_ADMIN_PASSWORD": "true"}):
            call_command("create_render_admin")

        user.refresh_from_db()
        self.assertTrue(user.check_password("A-strong-test-password-934!"))
        self.assertFalse(user.check_password("Original-password-934!"))

    def test_existing_non_admin_username_is_not_promoted(self):
        User = get_user_model()
        user = User.objects.create_user(
            username="renderadmin",
            email="admin@example.com",
            password="Original-password-934!",
        )

        with self.assertRaisesMessage(CommandError, "non-admin account"):
            call_command("create_render_admin")

        user.refresh_from_db()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_refuses_to_run_without_explicit_flag(self):
        with patch.dict(os.environ, {"CREATE_RENDER_ADMIN": "false"}):
            with self.assertRaisesMessage(CommandError, "CREATE_RENDER_ADMIN=true"):
                call_command("create_render_admin")
