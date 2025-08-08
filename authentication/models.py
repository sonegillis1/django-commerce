# accounts/models.py
import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone
from django.conf import settings
from datetime import timedelta


class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address.")
        if not username:
            raise ValueError("Users must have a username.")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # Magic link
    magic_link_token = models.UUIDField(default=None, null=True, blank=True)
    magic_link_expiry = models.DateTimeField(null=True, blank=True)

    # Verification code (e.g., OTP)
    verification_code = models.CharField(max_length=6, null=True, blank=True)
    verification_expiry = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    objects = UserManager()

    def generate_magic_link(self):
        self.magic_link_token = uuid.uuid4()
        self.magic_link_expiry = timezone.now() + timedelta(minutes=settings.MAGIC_LINK_EXPIRY)
        self.save()
        return self.magic_link_token

    def generate_verification_code(self):
        import random
        self.verification_code = str(random.randint(100000, 999999))
        self.verification_expiry = timezone.now() + timedelta(minutes=settings.VERIFICATION_CODE_EXPIRY)
        self.save()
        return self.verification_code

    def __str__(self):
        return self.email
