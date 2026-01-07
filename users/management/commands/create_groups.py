# create_groups.py
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.apps import apps


class Command(BaseCommand):
    help = 'Создает группы пользователей и назначает права'

    def handle(self, *args, **kwargs):
        # Получаем все модели
        models = apps.get_models()

        # Создаем группы
        groups = {
            'Администратор': [
                'add_user', 'change_user', 'delete_user', 'view_user',
                'add_service', 'change_service', 'delete_service', 'view_service',
                'add_campaign', 'change_campaign', 'delete_campaign', 'view_campaign',
                'add_lead', 'change_lead', 'delete_lead', 'view_lead', 'convert_lead',
                'add_contract', 'change_contract', 'delete_contract', 'view_contract',
                'add_client', 'change_client', 'delete_client', 'view_client',
            ],
            'Маркетолог': [
                'add_service', 'change_service', 'delete_service', 'view_service',
                'add_campaign', 'change_campaign', 'delete_campaign', 'view_campaign',
                'view_lead', 'view_contract', 'view_client',
            ],
            'Менеджер': [
                'view_service', 'view_campaign',
                'view_lead', 'add_lead', 'change_lead',
                'add_contract', 'change_contract', 'delete_contract', 'view_contract',
                'add_client', 'change_client', 'delete_client', 'view_client',
                'convert_lead',
            ],
            'Оператор': [
                'view_service', 'view_campaign',
                'add_lead', 'change_lead', 'view_lead',
                'view_contract', 'view_client',
            ]
        }

        for group_name, permissions in groups.items():
            group, created = Group.objects.get_or_create(name=group_name)

            if created:
                self.stdout.write(f'Создана группа: {group_name}')

            # Назначаем разрешения
            for perm in permissions:
                try:
                    app_label, codename = perm.split('_', 1)
                    permission = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=perm
                    )
                    group.permissions.add(permission)
                except Permission.DoesNotExist:
                    self.stdout.write(f'Разрешение не найдено: {perm}')

            group.save()

        self.stdout.write(self.style.SUCCESS('Группы созданы успешно!'))