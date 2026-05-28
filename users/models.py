from django.db import models
import random
from django.utils import timezone
from datetime import timedelta

class User(models.Model):
    email = models.EmailField(unique=True)
    fullname = models.CharField(max_length=200)
    wilaya = models.CharField(max_length=100)
    password = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.fullname



class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        return timezone.now() <= self.created_at + timedelta(minutes=10)