from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, get_object_or_404, render
from django.utils import timezone
from django.contrib import messages
from django.db.models import Q
from .models import Lead
from contracts.models import Contract
from clients.models import Client
from campaigns.models import Campaign
from datetime import date


class LeadListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Lead
    template_name = 'leads/lead_list.html'
    context_object_name = 'leads'
    permission_required = 'leads.can_view_lead'
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()

        # Получаем параметр поиска из GET-запроса
        search_query = self.request.GET.get('search', '').strip()
        status_filter = self.request.GET.get('status', '')
        campaign_filter = self.request.GET.get('campaign', '')

        # Применяем фильтры
        if search_query:
            queryset = queryset.filter(
                Q(full_name__icontains=search_query) |
                Q(phone__icontains=search_query) |
                Q(email__icontains=search_query)
            )

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        if campaign_filter:
            queryset = queryset.filter(campaign_id=campaign_filter)

        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Передаем параметры поиска в контекст
        context['search_query'] = self.request.GET.get('search', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['campaign_filter'] = self.request.GET.get('campaign', '')

        # Для фильтра по кампаниям
        context['all_campaigns'] = Campaign.objects.all()

        # Для статистики
        context['total_leads'] = Lead.objects.count()
        context['filtered_count'] = self.get_queryset().count()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        context['active_clients'] = Client.objects.filter(status='active').count()
        context['active_contracts'] = Contract.objects.count()

        return context


class LeadDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Lead
    template_name = 'leads/lead_detail.html'
    permission_required = 'leads.can_view_lead'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class LeadCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Lead
    template_name = 'leads/lead_form.html'
    fields = ['full_name', 'phone', 'email', 'campaign', 'status']
    permission_required = 'leads.can_add_lead'
    login_url = '/login/'
    success_url = reverse_lazy('lead-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['campaigns'] = Campaign.objects.all()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class LeadUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Lead
    template_name = 'leads/lead_form.html'
    fields = ['full_name', 'phone', 'email', 'campaign', 'status']
    permission_required = 'leads.can_change_lead'
    login_url = '/login/'
    success_url = reverse_lazy('lead-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['campaigns'] = Campaign.objects.all()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class LeadDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Lead
    template_name = 'leads/lead_confirm_delete.html'
    permission_required = 'leads.can_delete_lead'
    login_url = '/login/'
    success_url = reverse_lazy('lead-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ConvertLeadView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Переводит лида в клиента"""
    permission_required = 'leads.can_convert_lead'
    login_url = '/login/'

    def get(self, request, pk):
        lead = get_object_or_404(Lead, pk=pk)

        # Проверяем, не является ли уже клиентом
        if hasattr(lead, 'client'):
            messages.info(request, f'Лид {lead.full_name} уже является клиентом.')
            return redirect('client-detail', pk=lead.client.pk)

        context = {
            'lead': lead,
            'default_amount': lead.campaign.service.price if lead.campaign and lead.campaign.service else 1000,

            # Счетчики для бокового меню
            'leads_count': Lead.objects.count(),
            'today_leads': Lead.objects.filter(created_at__date=date.today()).count(),
            'contracts_count': Contract.objects.count(),
            'clients_count': Client.objects.count(),
        }
        return render(request, 'leads/convert_lead.html', context)

    def post(self, request, pk):
        lead = get_object_or_404(Lead, pk=pk)

        if hasattr(lead, 'client'):
            messages.info(request, f'Лид {lead.full_name} уже является клиентом.')
            return redirect('client-detail', pk=lead.client.pk)

        # Создаем контракт
        contract = Contract.objects.create(
            name=request.POST.get('contract_name', f"Контракт для {lead.full_name}"),
            service=lead.campaign.service if lead.campaign else None,
            lead=lead,
            amount=float(request.POST.get('amount', 0)),
            sign_date=timezone.now().date(),
            start_date=timezone.now().date(),
            end_date=(timezone.now() + timezone.timedelta(
                days=int(request.POST.get('period_days', 365))
            )).date()
        )

        # Создаем клиента
        client = Client.objects.create(
            lead=lead,
            contract=contract,
            status='active',
            notes=request.POST.get('notes', f"Создан из лида {lead.full_name}")
        )

        # Обновляем статус лида
        lead.status = 'converted'
        lead.save()

        messages.success(request, f'Лид {lead.full_name} успешно переведен в клиенты!')
        return redirect('client-detail', pk=client.pk)