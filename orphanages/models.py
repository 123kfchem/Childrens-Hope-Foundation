from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator

User = get_user_model()


class Orphanage(models.Model):
    """Orphanage model managed by admin"""
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone_regex = RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")
    phone = models.CharField(validators=[phone_regex], max_length=17)
    address = models.TextField()
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    image = models.ImageField(upload_to='orphanages/', blank=True, null=True)
    total_children = models.IntegerField(default=0)
    registration_number = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_orphanages')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Orphanage"
        verbose_name_plural = "Orphanages"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def total_donations(self):
        """Calculate total donations received"""
        return self.donations.filter(status='completed').count()
    
    @property
    def active_needs(self):
        """Get count of active needs"""
        return self.needs.filter(fulfilled=False).count()


class OrphanageUser(models.Model):
    """Users who can manage specific orphanages"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='orphanage_profile')
    orphanage = models.ForeignKey(Orphanage, on_delete=models.CASCADE, related_name='staff')
    is_manager = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Orphanage User"
        verbose_name_plural = "Orphanage Users"
        unique_together = ('user', 'orphanage')
    
    def __str__(self):
        return f"{self.user.username} - {self.orphanage.name}"


class Need(models.Model):
    """Items/needs posted by orphanages"""
    NEED_CATEGORIES = [
        ('food', 'Food & Groceries'),
        ('clothing', 'Clothing'),
        ('school_supplies', 'School Supplies'),
        ('medical', 'Medical Supplies'),
        ('toys', 'Toys & Entertainment'),
        ('furniture', 'Furniture'),
        ('other', 'Other'),
    ]
    
    orphanage = models.ForeignKey(Orphanage, on_delete=models.CASCADE, related_name='needs')
    category = models.CharField(max_length=50, choices=NEED_CATEGORIES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    quantity_needed = models.IntegerField(default=1)
    quantity_received = models.IntegerField(default=0)
    priority = models.IntegerField(default=5, help_text="Priority from 1-10, 10 being urgent")
    fulfilled = models.BooleanField(default=False)
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Need"
        verbose_name_plural = "Needs"
        ordering = ['-priority', '-created_at']
    
    def __str__(self):
        return f"{self.orphanage.name} - {self.title}"
    
    @property
    def progress_percentage(self):
        """Calculate donation progress"""
        if self.quantity_needed == 0:
            return 0
        return min(100, (self.quantity_received / self.quantity_needed) * 100)
    
    @property
    def is_completed(self):
        """Check if need is fully fulfilled"""
        return self.quantity_received >= self.quantity_needed or self.fulfilled
