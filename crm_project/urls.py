from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
                  path('admin/', admin.site.urls),

                  # Аутентификация
                  path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
                  path('logout/', auth_views.LogoutView.as_view(), name='logout'),

                  # Приложения
                  path('services/', include('services.urls')),
                  path('campaigns/', include('campaigns.urls')),
                  path('leads/', include('leads.urls')),
                  path('contracts/', include('contracts.urls')),
                  path('clients/', include('clients.urls')),

                  # Главная страница
                  path('', include('users.urls')),
              ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)