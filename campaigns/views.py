from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Count, Sum, Avg, F, Q, Value, FloatField, ExpressionWrapper, Case, When, DecimalField
from django.db.models.functions import Coalesce, Cast
from django.contrib import messages
from decimal import Decimal
from .models import Campaign
from leads.models import Lead
from clients.models import Client
from contracts.models import Contract
from services.models import Service
from datetime import date, timedelta


class CampaignListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Campaign
    template_name = 'campaigns/campaign_list.html'
    context_object_name = 'campaigns'
    permission_required = 'campaigns.can_view_campaign'
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()

        # Получаем параметры поиска из GET-запроса
        search_query = self.request.GET.get('search', '').strip()
        channel_filter = self.request.GET.get('channel', '')
        service_filter = self.request.GET.get('service', '')
        status_filter = self.request.GET.get('status', '')

        # Применяем фильтры
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(service__name__icontains=search_query)
            )

        if channel_filter:
            queryset = queryset.filter(channel=channel_filter)

        if service_filter:
            queryset = queryset.filter(service_id=service_filter)

        if status_filter == 'active':
            queryset = queryset.filter(
                start_date__lte=date.today(),
                end_date__gte=date.today()
            )
        elif status_filter == 'upcoming':
            queryset = queryset.filter(start_date__gt=date.today())
        elif status_filter == 'completed':
            queryset = queryset.filter(end_date__lt=date.today())

        return queryset.order_by('-start_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Передаем параметры поиска в контекст
        context['search_query'] = self.request.GET.get('search', '')
        context['channel_filter'] = self.request.GET.get('channel', '')
        context['service_filter'] = self.request.GET.get('service', '')
        context['status_filter'] = self.request.GET.get('status', '')

        # Для фильтров
        context['all_services'] = Service.objects.all()
        context['all_channels'] = Campaign.CHANNEL_CHOICES

        # Для статистики
        context['total_campaigns'] = Campaign.objects.count()
        context['active_campaigns'] = Campaign.objects.filter(
            start_date__lte=date.today(),
            end_date__gte=date.today()
        ).count()
        total_budget = Campaign.objects.aggregate(total=Sum('budget'))['total'] or Decimal('0')
        context['total_budget'] = float(total_budget)

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        context['active_clients'] = Client.objects.filter(status='active').count()
        context['active_contracts'] = Contract.objects.count()

        return context


class CampaignDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Campaign
    template_name = 'campaigns/campaign_detail.html'
    permission_required = 'campaigns.can_view_campaign'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Статистика по кампании
        campaign = self.object
        context['leads_stats'] = self.get_leads_statistics(campaign)
        context['financial_stats'] = self.get_financial_statistics(campaign)
        context['conversion_stats'] = self.get_conversion_statistics(campaign)
        context['recent_leads'] = campaign.leads.order_by('-created_at')[:10]
        context['recent_contracts'] = Contract.objects.filter(lead__campaign=campaign).order_by('-sign_date')[:10]

        # Для графика статусов лидов
        lead_statuses = campaign.leads.values('status').annotate(count=Count('id')).order_by('status')
        context['lead_status_data'] = [
            {'status': item['status'], 'count': item['count'],
             'display': dict(Lead.STATUS_CHOICES)[item['status']]}
            for item in lead_statuses
        ]

        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()

        return context

    def get_leads_statistics(self, campaign):
        """Статистика по лидам кампании"""
        leads = campaign.leads.all()
        total_leads = leads.count()

        return {
            'total': total_leads,
            'by_status': dict(leads.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'today': leads.filter(created_at__date=date.today()).count(),
            'week': leads.filter(created_at__date__gte=date.today() - timedelta(days=7)).count(),
            'month': leads.filter(created_at__date__gte=date.today() - timedelta(days=30)).count(),
            'avg_daily': total_leads / max((campaign.end_date - campaign.start_date).days, 1) if total_leads > 0 else 0,
        }

    def get_financial_statistics(self, campaign):
        """Финансовая статистика кампании"""
        contracts = Contract.objects.filter(lead__campaign=campaign)

        # Преобразуем Decimal в float для расчетов
        total_revenue_decimal = contracts.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        total_revenue = float(total_revenue_decimal)
        budget = float(campaign.budget)

        total_contracts = contracts.count()

        return {
            'budget': budget,
            'revenue': total_revenue,
            'contracts': total_contracts,
            'avg_contract_value': total_revenue / total_contracts if total_contracts > 0 else 0,
            'roi': ((total_revenue - budget) * 100.0 / budget) if budget > 0 else 0,
            'cost_per_lead': budget / self.get_leads_statistics(campaign)['total'] if
            self.get_leads_statistics(campaign)['total'] > 0 else 0,
        }

    def get_conversion_statistics(self, campaign):
        """Статистика конверсии"""
        leads = campaign.leads
        total_leads = leads.count()
        converted_leads = leads.filter(status='converted').count()
        clients = Client.objects.filter(lead__campaign=campaign)

        return {
            'total_leads': total_leads,
            'converted_leads': converted_leads,
            'conversion_rate': (converted_leads * 100.0 / total_leads) if total_leads > 0 else 0,
            'total_clients': clients.count(),
            'active_clients': clients.filter(status='active').count(),
            'client_retention_rate': self.calculate_retention_rate(campaign),
        }

    def calculate_retention_rate(self, campaign):
        """Расчет уровня удержания клиентов"""
        clients = Client.objects.filter(lead__campaign=campaign)
        if not clients.exists():
            return 0

        active_clients = clients.filter(status='active').count()
        return (active_clients * 100.0) / clients.count()


class CampaignCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Campaign
    template_name = 'campaigns/campaign_form.html'
    fields = ['name', 'service', 'channel', 'budget', 'start_date', 'end_date']
    permission_required = 'campaigns.can_add_campaign'
    login_url = '/login/'
    success_url = reverse_lazy('campaign-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context

    def form_valid(self, form):
        messages.success(self.request, f'Кампания "{form.instance.name}" успешно создана!')
        return super().form_valid(form)


class CampaignUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Campaign
    template_name = 'campaigns/campaign_form.html'
    fields = ['name', 'service', 'channel', 'budget', 'start_date', 'end_date']
    permission_required = 'campaigns.can_change_campaign'
    login_url = '/login/'
    success_url = reverse_lazy('campaign-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context

    def form_valid(self, form):
        messages.success(self.request, f'Кампания "{form.instance.name}" успешно обновлена!')
        return super().form_valid(form)


class CampaignDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Campaign
    template_name = 'campaigns/campaign_confirm_delete.html'
    permission_required = 'campaigns.can_delete_campaign'
    login_url = '/login/'
    success_url = reverse_lazy('campaign-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Счетчики для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()
        return context

    def delete(self, request, *args, **kwargs):
        campaign = self.get_object()
        messages.success(request, f'Кампания "{campaign.name}" успешно удалена!')
        return super().delete(request, *args, **kwargs)


class CampaignStatsView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """Расширенная статистика по рекламным кампаниям"""
    template_name = 'campaigns/campaign_stats.html'
    permission_required = 'campaigns.can_view_campaign'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Период для анализа (по умолчанию последние 30 дней)
        days = int(self.request.GET.get('days', 30))
        start_date = date.today() - timedelta(days=days)

        # Упрощаем запрос - сначала получаем базовую статистику
        campaigns_qs = Campaign.objects.all()

        # Получаем статистику для каждой кампании отдельно
        campaigns_with_stats = []
        for campaign in campaigns_qs:
            stats = self.get_campaign_stats(campaign, start_date)
            campaigns_with_stats.append(stats)

        # Общая статистика по всем кампаниям
        total_stats = self.get_total_statistics()

        # Статистика по каналам
        channel_stats = self.get_channel_statistics()

        # Топ кампаний по разным метрикам
        top_campaigns = self.get_top_campaigns(campaigns_with_stats)

        # Статистика по услугам
        service_stats = self.get_service_statistics()

        context.update({
            'campaigns': campaigns_with_stats,
            'total_stats': total_stats,
            'channel_stats': channel_stats,
            'top_campaigns': top_campaigns,
            'service_stats': service_stats,
            'days': days,
            'start_date': start_date,
            'end_date': date.today(),
            'today': date.today(),

            # Для бокового меню
            'leads_count': Lead.objects.count(),
            'today_leads': Lead.objects.filter(created_at__date=date.today()).count(),
            'contracts_count': Contract.objects.count(),
            'clients_count': Client.objects.count(),
            'active_clients': Client.objects.filter(status='active').count(),
            'active_contracts': Contract.objects.count(),
            'total_budget': float(Campaign.objects.aggregate(total=Sum('budget'))['total'] or Decimal('0')),
        })

        return context

    def get_campaign_stats(self, campaign, start_date):
        """Получить статистику для одной кампании"""
        # Статистика по лидам
        leads = campaign.leads.all()
        total_leads = leads.count()
        new_leads = leads.filter(status='new').count()
        contacted_leads = leads.filter(status='contacted').count()
        qualified_leads = leads.filter(status='qualified').count()
        converted_leads = leads.filter(status='converted').count()
        lost_leads = leads.filter(status='lost').count()

        # Статистика по контрактам
        contracts = Contract.objects.filter(lead__campaign=campaign)
        total_contracts = contracts.count()
        contract_amount_sum_decimal = contracts.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        contract_amount_sum = float(contract_amount_sum_decimal)
        contract_amount_avg_decimal = contracts.aggregate(avg=Avg('amount'))['avg'] or Decimal('0')
        contract_amount_avg = float(contract_amount_avg_decimal)

        # Статистика по клиентам
        clients = Client.objects.filter(lead__campaign=campaign)
        total_clients = clients.count()
        active_clients = clients.filter(status='active').count()

        # Статистика за период
        recent_leads = leads.filter(created_at__date__gte=start_date).count()
        recent_contracts = contracts.filter(sign_date__gte=start_date).count()
        recent_revenue_decimal = contracts.filter(sign_date__gte=start_date).aggregate(total=Sum('amount'))[
                                     'total'] or Decimal('0')
        recent_revenue = float(recent_revenue_decimal)

        # Расчеты
        conversion_rate = (converted_leads * 100.0 / total_leads) if total_leads > 0 else 0.0
        budget = float(campaign.budget)
        roi_calculation = ((contract_amount_sum - budget) * 100.0 / budget) if budget > 0 else 0.0
        cost_per_lead = budget / total_leads if total_leads > 0 else 0.0

        return {
            'campaign': campaign,
            'total_leads': total_leads,
            'new_leads': new_leads,
            'contacted_leads': contacted_leads,
            'qualified_leads': qualified_leads,
            'converted_leads': converted_leads,
            'lost_leads': lost_leads,
            'total_contracts': total_contracts,
            'contract_amount_sum': contract_amount_sum,
            'contract_amount_avg': contract_amount_avg,
            'total_clients': total_clients,
            'active_clients': active_clients,
            'recent_leads': recent_leads,
            'recent_contracts': recent_contracts,
            'recent_revenue': recent_revenue,
            'conversion_rate': conversion_rate,
            'roi_calculation': roi_calculation,
            'cost_per_lead': cost_per_lead,
            'budget': budget,
        }

    def get_total_statistics(self):
        """Общая статистика по всем кампаниям"""
        total_leads = Lead.objects.count()
        total_converted = Lead.objects.filter(status='converted').count()
        total_contracts = Contract.objects.count()

        # Преобразуем Decimal в float для расчетов
        total_revenue_decimal = Contract.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        total_revenue = float(total_revenue_decimal)

        total_budget_decimal = Campaign.objects.aggregate(total=Sum('budget'))['total'] or Decimal('0')
        total_budget = float(total_budget_decimal)

        total_clients = Client.objects.count()

        # Расчеты с преобразованием типов
        avg_conversion_rate = (total_converted * 100.0 / total_leads) if total_leads > 0 else 0.0
        avg_roi = ((total_revenue - total_budget) * 100.0 / total_budget) if total_budget > 0 else 0.0
        avg_cost_per_lead = total_budget / total_leads if total_leads > 0 else 0.0
        avg_contract_value = total_revenue / total_contracts if total_contracts > 0 else 0.0

        return {
            'total_campaigns': Campaign.objects.count(),
            'total_budget': total_budget,
            'total_leads': total_leads,
            'total_converted': total_converted,
            'total_contracts': total_contracts,
            'total_revenue': total_revenue,
            'total_clients': total_clients,
            'avg_conversion_rate': avg_conversion_rate,
            'avg_roi': avg_roi,
            'avg_cost_per_lead': avg_cost_per_lead,
            'avg_contract_value': avg_contract_value,
        }

    def get_channel_statistics(self):
        """Статистика по каналам продвижения"""
        channels = []
        for channel_code, channel_name in Campaign.CHANNEL_CHOICES:
            channel_campaigns = Campaign.objects.filter(channel=channel_code)

            if channel_campaigns.exists():
                # Получаем статистику для каждой кампании в канале
                channel_leads = 0
                channel_converted = 0
                channel_contracts = 0
                channel_revenue = 0.0
                channel_budget = 0.0

                for campaign in channel_campaigns:
                    leads = campaign.leads.all()
                    channel_leads += leads.count()
                    channel_converted += leads.filter(status='converted').count()

                    contracts = Contract.objects.filter(lead__campaign=campaign)
                    channel_contracts += contracts.count()

                    revenue_decimal = contracts.aggregate(total=Sum('amount'))['total'] or Decimal('0')
                    channel_revenue += float(revenue_decimal)

                    channel_budget += float(campaign.budget)

                total_campaigns = channel_campaigns.count()

                channels.append({
                    'name': channel_name,
                    'code': channel_code,
                    'stats': {
                        'total_campaigns': total_campaigns,
                        'total_budget': channel_budget,
                        'total_leads': channel_leads,
                        'total_contracts': channel_contracts,
                        'total_revenue': channel_revenue,
                        'avg_budget': channel_budget / total_campaigns if total_campaigns > 0 else 0,
                    },
                    'avg_leads': channel_leads / total_campaigns if total_campaigns > 0 else 0,
                    'conversion_rate': (channel_converted * 100.0 / channel_leads) if channel_leads > 0 else 0.0,
                    'roi': ((channel_revenue - channel_budget) * 100.0 / channel_budget) if channel_budget > 0 else 0.0,
                    'cost_per_lead': channel_budget / channel_leads if channel_leads > 0 else 0.0,
                    'avg_contract_value': channel_revenue / channel_contracts if channel_contracts > 0 else 0.0,
                })

        # Сортируем по ROI
        return sorted(channels, key=lambda x: x.get('roi', 0), reverse=True)

    def get_top_campaigns(self, campaigns_with_stats):
        """Топ кампаний по разным метрикам"""
        # Для конверсии (только кампании с лидами)
        campaigns_with_leads = [c for c in campaigns_with_stats if c['total_leads'] > 0]
        by_conversion = sorted(campaigns_with_leads,
                               key=lambda x: x['conversion_rate'],
                               reverse=True)[:5]

        # Для ROI (только кампании с бюджетом)
        campaigns_with_budget = [c for c in campaigns_with_stats if c['budget'] > 0]
        by_roi = sorted(campaigns_with_budget,
                        key=lambda x: x['roi_calculation'],
                        reverse=True)[:5]

        return {
            'by_leads': sorted(campaigns_with_stats, key=lambda x: x['total_leads'], reverse=True)[:5],
            'by_conversion': by_conversion,
            'by_revenue': sorted(campaigns_with_stats,
                                 key=lambda x: x['contract_amount_sum'],
                                 reverse=True)[:5],
            'by_roi': by_roi,
            'by_clients': sorted(campaigns_with_stats, key=lambda x: x['total_clients'], reverse=True)[:5],
        }

    def get_service_statistics(self):
        """Статистика по услугам"""
        services = []
        for service in Service.objects.all():
            service_campaigns = Campaign.objects.filter(service=service)

            if service_campaigns.exists():
                service_leads = 0
                service_converted = 0
                service_contracts = 0
                service_revenue = 0.0
                service_budget = 0.0

                for campaign in service_campaigns:
                    leads = campaign.leads.all()
                    service_leads += leads.count()
                    service_converted += leads.filter(status='converted').count()

                    contracts = Contract.objects.filter(lead__campaign=campaign)
                    service_contracts += contracts.count()

                    revenue_decimal = contracts.aggregate(total=Sum('amount'))['total'] or Decimal('0')
                    service_revenue += float(revenue_decimal)

                    service_budget += float(campaign.budget)

                total_campaigns = service_campaigns.count()

                services.append({
                    'service': service,
                    'stats': {
                        'total_campaigns': total_campaigns,
                        'total_budget': service_budget,
                        'total_leads': service_leads,
                        'total_contracts': service_contracts,
                        'total_revenue': service_revenue,
                    },
                    'conversion_rate': (service_converted * 100.0 / service_leads) if service_leads > 0 else 0.0,
                    'avg_leads_per_campaign': service_leads / total_campaigns if total_campaigns > 0 else 0,
                    'profitability': service_revenue - service_budget,
                })

        return sorted(services, key=lambda x: x['profitability'], reverse=True)[:10]


class CampaignPerformanceReportView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """Детальный отчет по эффективности кампаний"""
    template_name = 'campaigns/campaign_report.html'
    permission_required = 'campaigns.can_view_campaign'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        campaign_id = self.kwargs.get('pk')
        campaign = Campaign.objects.get(pk=campaign_id)

        # Детальная статистика
        context['campaign'] = campaign

        # Для бокового меню
        context['leads_count'] = Lead.objects.count()
        context['today_leads'] = Lead.objects.filter(created_at__date=date.today()).count()
        context['contracts_count'] = Contract.objects.count()
        context['clients_count'] = Client.objects.count()

        return context