from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Q, Sum, Count
from .models import Contract
from leads.models import Lead
from services.models import Service
from clients.models import Client
from datetime import date
from decimal import Decimal


class ContractListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Contract
    template_name = 'contracts/contract_list.html'
    context_object_name = 'contracts'
    permission_required = 'contracts.can_view_contract'
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()

        # Получаем параметры поиска из GET-запроса
        search_query = self.request.GET.get('search', '').strip()
        service_filter = self.request.GET.get('service', '')
        has_client_filter = self.request.GET.get('has_client', '')
        min_amount = self.request.GET.get('min_amount', '')
        max_amount = self.request.GET.get('max_amount', '')

        # Применяем фильтры
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(lead__full_name__icontains=search_query)
            )

        if service_filter:
            queryset = queryset.filter(service_id=service_filter)

        if has_client_filter == 'yes':
            queryset = queryset.filter(client__isnull=False)
        elif has_client_filter == 'no':
            queryset = queryset.filter(client__isnull=True)

        if min_amount:
            queryset = queryset.filter(amount__gte=float(min_amount))

        if max_amount:
            queryset = queryset.filter(amount__lte=float(max_amount))

        return queryset.order_by('-sign_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Передаем параметры поиска в контекст
        context['search_query'] = self.request.GET.get('search', '')
        context['service_filter'] = self.request.GET.get('service', '')
        context['has_client_filter'] = self.request.GET.get('has_client', '')
        context['min_amount'] = self.request.GET.get('min_amount', '')
        context['max_amount'] = self.request.GET.get('max_amount', '')

        # Для фильтров
        context['all_services'] = Service.objects.all()

        # Для статистики
        context['total_contracts'] = Contract.objects.count()
        context['filtered_count'] = self.get_queryset().count()

        # Считаем общую сумму контрактов
        total_amount_decimal = Contract.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        context['total_amount'] = float(total_amount_decimal)

        # Считаем сумму отфильтрованных контрактов
        filtered_amount_decimal = self.get_queryset().aggregate(total=Sum('amount'))['total'] or Decimal('0')
        context['filtered_amount'] = float(filtered_amount_decimal)

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count() if 'clients' in globals() else 0
        context['active_contracts'] = Contract.objects.count()
        context['active_clients'] = Client.objects.filter(status='active').count() if 'clients' in globals() else 0

        return context


class ContractDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Contract
    template_name = 'contracts/contract_detail.html'
    permission_required = 'contracts.can_view_contract'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count() if 'clients' in globals() else 0
        return context


class ContractCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Contract
    template_name = 'contracts/contract_form.html'
    fields = ['name', 'service', 'lead', 'document', 'sign_date', 'start_date', 'end_date', 'amount']
    permission_required = 'contracts.can_add_contract'
    login_url = '/login/'
    success_url = reverse_lazy('contract-list')

    def get_initial(self):
        initial = super().get_initial()
        if 'lead_id' in self.kwargs:
            try:
                lead = Lead.objects.get(pk=self.kwargs['lead_id'])
                initial['lead'] = lead
                # Предлагаем название контракта по умолчанию
                initial['name'] = f"Контракт для {lead.full_name}"
            except Lead.DoesNotExist:
                pass
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Показываем лидов без контрактов или всех (если редактируем)
        context['leads'] = Lead.objects.filter(contracts__isnull=True)
        context['services'] = Service.objects.all()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count() if 'clients' in globals() else 0
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Если передан lead_id, предварительно выбираем этого лида
        if 'lead_id' in self.kwargs:
            try:
                lead = Lead.objects.get(pk=self.kwargs['lead_id'])
                form.fields['lead'].initial = lead
                # Предлагаем услугу из кампании лида, если есть
                if lead.campaign and lead.campaign.service:
                    form.fields['service'].initial = lead.campaign.service
            except Lead.DoesNotExist:
                pass
        else:
            # Фильтруем лидов без контрактов
            form.fields['lead'].queryset = Lead.objects.filter(contracts__isnull=True)
        return form


class ContractUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Contract
    template_name = 'contracts/contract_form.html'
    fields = ['name', 'service', 'lead', 'document', 'sign_date', 'start_date', 'end_date', 'amount']
    permission_required = 'contracts.can_change_contract'
    login_url = '/login/'
    success_url = reverse_lazy('contract-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # При редактировании показываем всех лидов
        context['leads'] = Lead.objects.all()
        context['services'] = Service.objects.all()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count() if 'clients' in globals() else 0
        return context


class ContractDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Contract
    template_name = 'contracts/contract_confirm_delete.html'
    permission_required = 'contracts.can_delete_contract'
    login_url = '/login/'
    success_url = reverse_lazy('contract-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count() if 'clients' in globals() else 0
        return context