from django.db import models
from django.urls import reverse
from services.models import Service
from leads.models import Lead


class Contract(models.Model):
    """Модель для контрактов"""
    name = models.CharField('Название контракта', max_length=200, unique=True)
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        verbose_name='Услуга',
        related_name='contracts'
    )
    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        verbose_name='Клиент',
        related_name='contracts'
    )
    document = models.FileField('Документ', upload_to='contracts/', null=True, blank=True)
    sign_date = models.DateField('Дата заключения')
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    amount = models.DecimalField('Сумма', max_digits=15, decimal_places=2)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Контракт'
        verbose_name_plural = 'Контракты'
        permissions = [
            ('can_view_contract', 'Может просматривать контракты'),
            ('can_add_contract', 'Может добавлять контракты'),
            ('can_change_contract', 'Может изменять контракты'),
            ('can_delete_contract', 'Может удалять контракты'),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('contract-detail', kwargs={'pk': self.pk})