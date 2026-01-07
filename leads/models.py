from django.db import models
from django.urls import reverse
from campaigns.models import Campaign


class Lead(models.Model):
    """Модель для потенциальных клиентов"""
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('contacted', 'Связались'),
        ('qualified', 'Квалифицирован'),
        ('converted', 'Конвертирован'),
        ('lost', 'Потерян'),
    ]

    full_name = models.CharField('Ф.И.О.', max_length=200)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email')
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Рекламная кампания',
        related_name='leads'
    )
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Потенциальный клиент'
        verbose_name_plural = 'Потенциальные клиенты'
        permissions = [
            ('can_view_lead', 'Может просматривать лидов'),
            ('can_add_lead', 'Может добавлять лидов'),
            ('can_change_lead', 'Может изменять лидов'),
            ('can_delete_lead', 'Может удалять лидов'),
            ('can_convert_lead', 'Может конвертировать лидов'),  # ← ДОБАВЬ ЭТУ СТРОКУ
        ]

    def __str__(self):
        return self.full_name

    def get_absolute_url(self):
        return reverse('lead-detail', kwargs={'pk': self.pk})