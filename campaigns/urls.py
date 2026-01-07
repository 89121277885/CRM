from django.urls import path
from . import views

urlpatterns = [
    path('', views.CampaignListView.as_view(), name='campaign-list'),
    path('<int:pk>/', views.CampaignDetailView.as_view(), name='campaign-detail'),
    path('create/', views.CampaignCreateView.as_view(), name='campaign-create'),
    path('<int:pk>/update/', views.CampaignUpdateView.as_view(), name='campaign-update'),
    path('<int:pk>/delete/', views.CampaignDeleteView.as_view(), name='campaign-delete'),
    path('stats/', views.CampaignStatsView.as_view(), name='campaign-stats'),
]