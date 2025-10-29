from django.contrib import admin
from .models import Donation, Notification, TransparencyReport


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ['donor', 'need', 'donation_type', 'status', 'quantity', 'amount', 'created_at']
    list_filter = ['status', 'donation_type', 'created_at']
    search_fields = ['donor__username', 'need__title']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'message']
    date_hierarchy = 'created_at'


@admin.register(TransparencyReport)
class TransparencyReportAdmin(admin.ModelAdmin):
    list_display = ['orphanage', 'title', 'report_period_start', 'report_period_end', 'total_donations_received', 'created_at']
    list_filter = ['created_at']
    search_fields = ['orphanage__name', 'title']
    date_hierarchy = 'created_at'
