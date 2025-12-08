from django.db import models
from decimal import Decimal
from django.contrib.auth import get_user_model
from orphanages.models import Need
from typing import cast, Any

User = get_user_model()


class Donation(models.Model):
    """Donations made by donors to fulfill needs"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    DONATION_TYPES = [
        ('item', 'Item Donation'),
        ('money', 'Monetary Donation'),
        ('service', 'Service/Volunteer'),
    ]
    
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='donations')
    need = models.ForeignKey(Need, on_delete=models.CASCADE, related_name='donations')
    donation_type = models.CharField(max_length=20, choices=DONATION_TYPES, default='item')
    quantity = models.IntegerField(default=1)  # type: ignore[arg-type]
    amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_approved = models.BooleanField(default=False)  # type: ignore[arg-type]
    notes = models.TextField(blank=True)
    estimated_delivery = models.DateField(blank=True, null=True)
    actual_delivery = models.DateField(blank=True, null=True)
    proof_image = models.ImageField(upload_to='donations/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Donation"
        verbose_name_plural = "Donations"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.donor} donated to {self.need}"
    
    def save(self, *args, **kwargs):
        """Auto-update need fulfillment when donation is completed"""
        super().save(*args, **kwargs)
        
        # If donation is completed, update the need's quantity received
        if self.status == 'completed' and self.donation_type in ['item', 'service']:
            need = cast(Any, self.need)
            need.quantity_received += self.quantity
            
            # Check if need is fully fulfilled
            if need.quantity_received >= need.quantity_needed:
                need.fulfilled = True
            need.save()


class Notification(models.Model):
    """Notifications for users"""
    NOTIFICATION_TYPES = [
        ('donation_received', 'Donation Received'),
        ('donation_completed', 'Donation Completed'),
        ('need_posted', 'New Need Posted'),
        ('need_fulfilled', 'Need Fulfilled'),
        ('orphanage_approved', 'Orphanage Approved'),
        ('donation_update', 'Donation Update'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)  # type: ignore[arg-type]
    related_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user} - {self.title}"


class TransparencyReport(models.Model):
    """Transparency reports showing donation impact"""
    orphanage = models.ForeignKey('orphanages.Orphanage', on_delete=models.CASCADE, related_name='reports')
    donation = models.ForeignKey('Donation', on_delete=models.CASCADE, related_name='impact_reports', blank=True, null=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    report_period_start = models.DateField()
    report_period_end = models.DateField()
    total_donations_received = models.IntegerField(default=0)  # type: ignore[arg-type]
    total_amount_received = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    items_received = models.TextField(help_text="List of items received")
    impact_description = models.TextField(help_text="How donations were used")
    report_image = models.ImageField(upload_to='reports/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Transparency Report"
        verbose_name_plural = "Transparency Reports"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.orphanage.name} - {self.title}"
