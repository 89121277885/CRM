from django.db import models
from django.contrib.auth.models import User, Group
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """Расширенная модель пользователя"""
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('marketer', 'Маркетолог'),
        ('manager', 'Менеджер'),
        ('operator', 'Оператор'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField('Роль', max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    department = models.CharField('Отдел', max_length=100, blank=True)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Создание профиля пользователя при создании пользователя"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Сохранение профиля пользователя"""
    if hasattr(instance, 'profile'):
        instance.profile.save()