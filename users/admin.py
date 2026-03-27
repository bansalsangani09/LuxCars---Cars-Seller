from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from django.utils import timezone

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'verified', 'user_rating', 'date_joined')
    list_filter = ('role', 'verified', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone_number', 'address', 'profile_picture', 
                      'date_of_birth', 'bio', 'verified', 'user_rating', 'total_ratings')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('email', 'role', 'phone_number', 'date_of_birth')
        }),
    )

admin.site.register(User, CustomUserAdmin)
