from django.urls import path
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from . import views  # Импортируем views если они есть

urlpatterns = [
    path('', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.DashboardView.as_view(), name='dashboard'),
    # Удали или закомментируй строку с profile если нет ProfileView
    # path('profile/', views.ProfileView.as_view(), name='profile'),
]