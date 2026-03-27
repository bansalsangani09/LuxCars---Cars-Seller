from django.contrib import admin
from .models import Car, CarPhoto, Message

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model', 'year', 'price', 'seller', 'created_at', 'is_sold')
    list_filter = ('brand', 'year', 'fuel_type', 'transmission', 'is_sold')
    search_fields = ('brand', 'model', 'description')
    date_hierarchy = 'created_at'

@admin.register(CarPhoto)
class CarPhotoAdmin(admin.ModelAdmin):
    list_display = ('car', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('car__brand', 'car__model')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'sender', 'receiver', 'car', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('subject', 'message', 'sender__username', 'receiver__username')
