from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Order, OrderItem
from .serializers import (
    OrderSerializer, OrderCreateSerializer, OrderItemSerializer
)


class OrderListView(generics.ListCreateAPIView):
    """Simple Order list and create view"""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = ['django_filters.rest_framework.DjangoFilterBackend']
    filterset_fields = ['status']
    ordering_fields = ['created_at', 'total_amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Order detail view"""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderCreateView(generics.CreateAPIView):
    """Simple Order creation view"""
    serializer_class = OrderCreateSerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_history(request):
    """Simple Order history endpoint"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_stats(request):
    """Simple Order statistics endpoint"""
    user = request.user
    
    stats = {
        'total_orders': user.orders.count(),
        'pending_orders': user.orders.filter(status='pending').count(),
        'completed_orders': user.orders.filter(status='completed').count(),
        'total_spent': sum(order.total_amount for order in user.orders.filter(status='completed')),
        'average_order_value': 0,
    }
    
    completed_orders = user.orders.filter(status='completed')
    if completed_orders.exists():
        stats['average_order_value'] = stats['total_spent'] / completed_orders.count()
    
    return Response(stats)
