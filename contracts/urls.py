from django.urls import path
from . import views

urlpatterns = [
    path('', views.ContractListView.as_view(), name='contract-list'),
    path('<int:pk>/', views.ContractDetailView.as_view(), name='contract-detail'),
    path('create/', views.ContractCreateView.as_view(), name='contract-create'),
    path('create/<int:lead_id>/', views.ContractCreateView.as_view(), name='contract-create-for-lead'),
    path('<int:pk>/update/', views.ContractUpdateView.as_view(), name='contract-update'),
    path('<int:pk>/delete/', views.ContractDeleteView.as_view(), name='contract-delete'),
]