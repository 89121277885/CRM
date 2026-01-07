from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from .models import Service
from leads.models import Lead
from contracts.models import Contract
from clients.models import Client
from datetime import date


class ServiceListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'
    permission_required = 'services.can_view_service'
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


class ServiceDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Service
    template_name = 'services/service_detail.html'
    permission_required = 'services.can_view_service'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ServiceCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Service
    template_name = 'services/service_form.html'
    fields = ['name', 'description', 'price']
    permission_required = 'services.can_add_service'
    login_url = '/login/'
    success_url = reverse_lazy('service-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ServiceUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Service
    template_name = 'services/service_form.html'
    fields = ['name', 'description', 'price']
    permission_required = 'services.can_change_service'
    login_url = '/login/'
    success_url = reverse_lazy('service-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context


class ServiceDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Service
    template_name = 'services/service_confirm_delete.html'
    permission_required = 'services.can_delete_service'
    login_url = '/login/'
    success_url = reverse_lazy('service-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context