from django.contrib import admin
from .models import Contract

@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ('name', 'service', 'lead', 'amount', 'sign_date')
    search_fields = ('name', 'lead__full_name')
    list_filter = ('sign_date', 'service')
    ordering = ('-sign_date',)