from django.db import models
from django.urls import reverse


class Service(models.Model):
    """Модель для услуг"""
    name = models.CharField('Название услуги', max_length=200, unique=True)
    description = models.TextField('Описание')
    price = models.DecimalField('Стоимость', max_digits=10, decimal_places=2)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        permissions = [
            ('can_view_service', 'Может просматривать услуги'),
            ('can_add_service', 'Может добавлять услуги'),
            ('can_change_service', 'Может изменять услуги'),
            ('can_delete_service', 'Может удалять услуги'),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('service-detail', kwargs={'pk': self.pk})