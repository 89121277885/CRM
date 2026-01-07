from django.contrib import admin
from .models import Lead

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email', 'campaign', 'status', 'created_at')
    search_fields = ('full_name', 'phone', 'email')
    list_filter = ('status', 'campaign', 'created_at')
    ordering = ('-created_at',)