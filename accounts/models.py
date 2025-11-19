# pyright: reportArgumentType=false
from django.contrib.auth.models import AbstractUser
from django.db import models
from typing import cast


class Donor(AbstractUser):
    """Custom user model for donors"""
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_donor = models.BooleanField(default=True)  # type: ignore
    
    class Meta:
        verbose_name = "Donor"
        verbose_name_plural = "Donors"
    
    def __str__(self):
        return self.username


class AdminUser(models.Model):
    """Admin user profile"""
    user = models.OneToOneField(Donor, on_delete=models.CASCADE, related_name='admin_profile')
    is_super_admin = models.BooleanField(default=False)  # type: ignore
    
    class Meta:
        verbose_name = "Admin User"
        verbose_name_plural = "Admin Users"
    
    def __str__(self):
        user = cast(Donor, self.user)
        return f"Admin: {user.username}"
