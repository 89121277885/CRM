from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from leads.models import Lead
from contracts.models import Contract
from clients.models import Client
from campaigns.models import Campaign
from services.models import Service
from datetime import date, timedelta


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Основная статистика
        today = date.today()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        context.update({
            # Количественные показатели
            'total_leads': Lead.objects.count(),
            'today_leads': Lead.objects.filter(created_at__date=today).count(),
            'week_leads': Lead.objects.filter(created_at__date__gte=week_ago).count(),
            'total_contracts': Contract.objects.count(),
            'total_clients': Client.objects.count(),
            'active_clients': Client.objects.filter(status='active').count(),
            'total_campaigns': Campaign.objects.count(),
            'total_services': Service.objects.count(),

            # Финансовые показатели
            'total_revenue': Contract.objects.aggregate(total=Sum('amount'))['total'] or 0,
            'month_revenue': Contract.objects.filter(
                sign_date__gte=month_ago
            ).aggregate(total=Sum('amount'))['total'] or 0,

            # Для бокового меню
            'leads_count': Lead.objects.count(),
            'contracts_count': Contract.objects.count(),
            'clients_count': Client.objects.count(),
            'active_contracts': Contract.objects.count(),
        })

        # Статистика по статусам лидов
        lead_statuses = Lead.objects.values('status').annotate(count=Count('id'))
        context['lead_status_stats'] = {item['status']: item['count'] for item in lead_statuses}

        # Последние лиды
        context['recent_leads'] = Lead.objects.order_by('-created_at')[:5]

        # Последние контракты
        context['recent_contracts'] = Contract.objects.order_by('-sign_date')[:5]

        # Активные кампании
        context['active_campaigns'] = Campaign.objects.filter(
            end_date__gte=today,
            start_date__lte=today
        )[:5]

        return context