from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect
from .models import Client
from leads.models import Lead
from contracts.models import Contract
from datetime import date


class ClientListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Client
    template_name = 'clients/client_list.html'
    context_object_name = 'clients'
    permission_required = 'clients.can_view_client'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        context['active_clients'] = Client.objects.filter(status='active').count()
        context['active_contracts'] = Contract.objects.count()
        return context


class ClientDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Client
    template_name = 'clients/client_detail.html'
    permission_required = 'clients.can_view_client'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ClientCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Client
    template_name = 'clients/client_form.html'
    fields = ['lead', 'contract', 'status', 'notes']
    permission_required = 'clients.can_add_client'
    login_url = '/login/'
    success_url = reverse_lazy('client-list')

    def get_initial(self):
        initial = super().get_initial()
        if 'lead_id' in self.kwargs:
            try:
                lead = Lead.objects.get(pk=self.kwargs['lead_id'])
                initial['lead'] = lead
            except Lead.DoesNotExist:
                pass
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Получаем только лидов, которые еще не стали клиентами
        context['leads'] = Lead.objects.filter(
            client__isnull=True,
            status__in=['new', 'contacted', 'qualified']
        )
        context['contracts'] = Contract.objects.filter(client__isnull=True)

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Если передан lead_id, предварительно выбираем этого лида
        if 'lead_id' in self.kwargs:
            try:
                lead = Lead.objects.get(pk=self.kwargs['lead_id'])
                form.fields['lead'].initial = lead
                # Фильтруем контракты, относящиеся к этому лиду
                form.fields['contract'].queryset = Contract.objects.filter(lead=lead, client__isnull=True)
            except Lead.DoesNotExist:
                pass
        else:
            # Если нет lead_id, показываем все лиды без клиентов
            form.fields['lead'].queryset = Lead.objects.filter(
                client__isnull=True,
                status__in=['new', 'contacted', 'qualified']
            )
        return form


class ClientUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Client
    template_name = 'clients/client_form.html'
    fields = ['lead', 'contract', 'status', 'notes']
    permission_required = 'clients.can_change_client'
    login_url = '/login/'
    success_url = reverse_lazy('client-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # При редактировании показываем всех лидов
        context['leads'] = Lead.objects.all()
        context['contracts'] = Contract.objects.all()

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ClientDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Client
    template_name = 'clients/client_confirm_delete.html'
    permission_required = 'clients.can_delete_client'
    login_url = '/login/'
    success_url = reverse_lazy('client-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context