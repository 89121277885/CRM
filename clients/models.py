from django.db import models
from django.urls import reverse
from leads.models import Lead
from contracts.models import Contract


class Client(models.Model):
    """Модель для активных клиентов"""
    STATUS_CHOICES = [
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
        ('suspended', 'Приостановлен'),
    ]

    lead = models.OneToOneField(
        Lead,
        on_delete=models.CASCADE,
        verbose_name='Потенциальный клиент',
        related_name='client'
    )
    contract = models.OneToOneField(
        Contract,
        on_delete=models.CASCADE,
        verbose_name='Контракт',
        related_name='client'
    )
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    notes = models.TextField('Примечания', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Активный клиент'
        verbose_name_plural = 'Активные клиенты'
        permissions = [
            ('can_view_client', 'Может просматривать клиентов'),
            ('can_add_client', 'Может добавлять клиентов'),
            ('can_change_client', 'Может изменять клиентов'),
            ('can_delete_client', 'Может удалять клиентов'),
        ]

    def __str__(self):
        return f"Клиент: {self.lead.full_name}"

    def get_absolute_url(self):
        return reverse('client-detail', kwargs={'pk': self.pk})
