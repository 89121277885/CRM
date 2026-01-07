from django.db import models
from django.urls import reverse
from services.models import Service


class Campaign(models.Model):
    """Модель для рекламных кампаний"""
    CHANNEL_CHOICES = [
        ('social', 'Социальные сети'),
        ('email', 'Email-рассылка'),
        ('seo', 'SEO'),
        ('context', 'Контекстная реклама'),
        ('offline', 'Офлайн-реклама'),
    ]

    name = models.CharField('Название кампании', max_length=200, unique=True)
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        verbose_name='Рекламируемая услуга',
        related_name='campaigns'
    )
    channel = models.CharField('Канал продвижения', max_length=50, choices=CHANNEL_CHOICES)
    budget = models.DecimalField('Бюджет', max_digits=15, decimal_places=2)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Рекламная кампания'
        verbose_name_plural = 'Рекламные кампании'
        permissions = [
            ('can_view_campaign', 'Может просматривать кампании'),
            ('can_add_campaign', 'Может добавлять кампании'),
            ('can_change_campaign', 'Может изменять кампании'),
            ('can_delete_campaign', 'Может удалять кампании'),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('campaign-detail', kwargs={'pk': self.pk})