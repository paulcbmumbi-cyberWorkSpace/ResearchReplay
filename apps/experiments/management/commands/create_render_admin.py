import os

from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the initial Render admin account when explicitly enabled."

    def handle(self, *args, **options):
        if os.environ.get("CREATE_RENDER_ADMIN") != "true":
            raise CommandError("Set CREATE_RENDER_ADMIN=true to enable admin creation.")

        username = os.environ.get("RENDER_ADMIN_USERNAME", "").strip()
        email = os.environ.get("RENDER_ADMIN_EMAIL", "").strip()
        password = os.environ.get("RENDER_ADMIN_PASSWORD", "")
        if not username or not email or not password:
            raise CommandError(
                "Set RENDER_ADMIN_USERNAME, RENDER_ADMIN_EMAIL, "
                "and RENDER_ADMIN_PASSWORD."
            )

        User = get_user_model()
        existing_user = User.objects.filter(**{User.USERNAME_FIELD: username}).first()
        if existing_user:
            if not (existing_user.is_staff and existing_user.is_superuser):
                raise CommandError(
                    "That username already belongs to a non-admin account. "
                    "Choose a different RENDER_ADMIN_USERNAME."
                )
            if os.environ.get("RESET_RENDER_ADMIN_PASSWORD") != "true":
                self.stdout.write("The admin account already exists; no changes made.")
                return
            user = existing_user
        else:
            user = User(**{User.USERNAME_FIELD: username}, email=email)
        try:
            password_validation.validate_password(password, user=user)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages)) from error

        if existing_user:
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write("Updated the Render admin password.")
        else:
            User.objects.create_superuser(
                **{User.USERNAME_FIELD: username},
                email=email,
                password=password,
            )
            self.stdout.write("Created the initial Render admin account.")
