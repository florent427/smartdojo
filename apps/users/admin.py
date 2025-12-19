"""Admin configuration for Users app."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin configuration."""
    
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'current_belt', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff', 'current_belt')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        (_('SmartDojo'), {
            'fields': ('role', 'current_belt', 'avatar', 'bio', 'phone'),
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (_('SmartDojo'), {
            'fields': ('role', 'current_belt'),
        }),
    )
