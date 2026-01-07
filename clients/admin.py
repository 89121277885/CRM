from django.contrib import admin
from .models import Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('lead', 'contract', 'status', 'created_at')
    search_fields = ('lead__full_name', 'contract__name')
    list_filter = ('status', 'created_at')
    ordering = ('-created_at',)