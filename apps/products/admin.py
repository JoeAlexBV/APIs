from django.contrib import admin
from .models import (
    Category, Product, ProductImage, ProductVariant, 
    ProductReview, InventoryLog
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_active', 'created_at')
    list_filter = ('is_active', 'parent', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'price', 'status', 'stock_quantity', 'is_featured', 'created_at')
    list_filter = ('status', 'is_featured', 'is_digital', 'category', 'created_at')
    search_fields = ('name', 'sku', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'is_primary', 'sort_order', 'created_at')
    list_filter = ('is_primary', 'created_at')
    search_fields = ('product__name', 'alt_text')
    ordering = ('product', 'sort_order')


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'sku', 'price', 'stock_quantity', 'is_active')
    list_filter = ('is_active', 'product')
    search_fields = ('product__name', 'name', 'sku')
    ordering = ('product', 'name')


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'is_approved', 'is_verified_purchase', 'created_at')
    list_filter = ('rating', 'is_approved', 'is_verified_purchase', 'created_at')
    search_fields = ('product__name', 'user__username', 'title')
    ordering = ('-created_at',)


@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = ('product', 'action', 'quantity_change', 'previous_quantity', 'new_quantity', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('product__name', 'reason', 'reference')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
