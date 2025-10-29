from django.contrib import admin
from .models import Orphanage, OrphanageUser, Need


@admin.register(Orphanage)
class OrphanageAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'email', 'phone', 'status', 'total_children', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'contact_person', 'email', 'registration_number']
    readonly_fields = ['created_at', 'updated_at', 'total_donations', 'active_needs']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'image')
        }),
        ('Contact Information', {
            'fields': ('contact_person', 'email', 'phone', 'address')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude')
        }),
        ('Details', {
            'fields': ('total_children', 'registration_number', 'status')
        }),
        ('Statistics', {
            'fields': ('total_donations', 'active_needs')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        })
    )


@admin.register(OrphanageUser)
class OrphanageUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'orphanage', 'is_manager', 'created_at']
    list_filter = ['is_manager', 'created_at']
    search_fields = ['user__username', 'orphanage__name']


@admin.register(Need)
class NeedAdmin(admin.ModelAdmin):
    list_display = ['title', 'orphanage', 'category', 'priority', 'quantity_needed', 'quantity_received', 'fulfilled', 'created_at']
    list_filter = ['category', 'priority', 'fulfilled', 'created_at']
    search_fields = ['title', 'description', 'orphanage__name']
