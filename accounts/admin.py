from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Donor, AdminUser


class DonorAdmin(BaseUserAdmin):
    """Custom admin for Donor model"""
    list_display = ['username', 'email', 'phone_number', 'is_donor', 'is_staff', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_donor', 'date_joined']
    search_fields = ['username', 'email', 'phone_number']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('phone_number', 'address', 'profile_picture', 'is_donor')}),
    )


admin.site.register(Donor, DonorAdmin)
admin.site.register(AdminUser)
