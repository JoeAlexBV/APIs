from django.urls import path
from . import views

urlpatterns = [
    # Simple Order endpoints
    path('', views.OrderListView.as_view(), name='order-list'),
    path('create/', views.OrderCreateView.as_view(), name='order-create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('history/', views.order_history, name='order-history'),
    path('stats/', views.order_stats, name='order-stats'),
]
