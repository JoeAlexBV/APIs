from django.urls import path
from . import views

urlpatterns = [
    # Simple Category endpoints
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
    
    # Simple Product endpoints
    path('', views.ProductListView.as_view(), name='product-list'),
    path('<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('stats/', views.product_stats, name='product-stats'),
    path('featured/', views.featured_products, name='featured-products'),
    
    # Simple Product images
    path('<int:product_id>/images/', views.ProductImageListView.as_view(), name='product-image-list'),
    path('<int:product_id>/images/<int:pk>/', views.ProductImageDetailView.as_view(), name='product-image-detail'),
]
