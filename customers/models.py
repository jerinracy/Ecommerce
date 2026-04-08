import uuid
import datetime
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="customer")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    verification_status = models.BooleanField(default=False)

    def __str__(self):
        if self.user.first_name:
            return f"{self.user.first_name} {self.user.last_name}"
        return self.user.username
    
    
    
class EmailVerify(models.Model):
    user = models.ForeignKey(User,  on_delete=models.DO_NOTHING, related_name="email_token")
    token = models.CharField(max_length=120, default=uuid.uuid4)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.token
    
    def is_valid(self):
        return not self.is_used
    

class ResetPassword(models.Model):
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name="password_token")
    token = models.CharField(max_length=120, default=uuid.uuid4)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.token
    
    def is_valid(self):
        if self.is_used:
            return False
        expire_time = self.created_at + datetime.timedelta(hours=1)
        return timezone.now() < expire_time
    
class Address(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='addresses'
    )

    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=50)

    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)

    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)

    label = models.CharField(max_length=50, blank=True)  # Home, Work
    delivery_instructions = models.TextField(blank=True)

    is_default = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.address_line1}"
