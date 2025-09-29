from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.products.models import Category, Product, ProductImage
from apps.orders.models import Coupon
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Create sample data for the API demo'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create sample users
        self.create_users()
        
        # Create categories
        self.create_categories()
        
        # Create products
        self.create_products()
        
        # Create coupons
        self.create_coupons()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created sample data!')
        )

    def create_users(self):
        """Create sample users"""
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@example.com',
                'password': 'admin123',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'password': 'password123',
                'first_name': 'John',
                'last_name': 'Doe',
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'password': 'password123',
                'first_name': 'Jane',
                'last_name': 'Smith',
            },
        ]
        
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults=user_data
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(f'Created user: {user.username}')

    def create_categories(self):
        """Create sample categories"""
        categories_data = [
            {
                'name': 'Electronics',
                'description': 'Electronic devices and gadgets',
            },
            {
                'name': 'Clothing',
                'description': 'Fashion and apparel',
            },
            {
                'name': 'Books',
                'description': 'Books and literature',
            },
            {
                'name': 'Home & Garden',
                'description': 'Home improvement and garden supplies',
            },
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')

    def create_products(self):
        """Create sample products"""
        electronics = Category.objects.get(name='Electronics')
        clothing = Category.objects.get(name='Clothing')
        books = Category.objects.get(name='Books')
        
        products_data = [
            {
                'name': 'Smartphone',
                'description': 'Latest generation smartphone with advanced features',
                'short_description': 'High-end smartphone',
                'sku': 'PHONE-001',
                'price': Decimal('699.99'),
                'category': electronics,
                'stock_quantity': 50,
                'is_featured': True,
            },
            {
                'name': 'Laptop',
                'description': 'Powerful laptop for work and gaming',
                'short_description': 'Gaming laptop',
                'sku': 'LAPTOP-001',
                'price': Decimal('1299.99'),
                'category': electronics,
                'stock_quantity': 25,
                'is_featured': True,
            },
            {
                'name': 'T-Shirt',
                'description': 'Comfortable cotton t-shirt',
                'short_description': 'Cotton t-shirt',
                'sku': 'TSHIRT-001',
                'price': Decimal('19.99'),
                'category': clothing,
                'stock_quantity': 100,
            },
            {
                'name': 'Python Programming Book',
                'description': 'Comprehensive guide to Python programming',
                'short_description': 'Python programming guide',
                'sku': 'BOOK-001',
                'price': Decimal('49.99'),
                'category': books,
                'stock_quantity': 75,
            },
        ]
        
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                sku=product_data['sku'],
                defaults=product_data
            )
            if created:
                self.stdout.write(f'Created product: {product.name}')

    def create_coupons(self):
        """Create sample coupons"""
        coupons_data = [
            {
                'code': 'WELCOME10',
                'name': 'Welcome Discount',
                'description': '10% off for new customers',
                'type': 'percentage',
                'value': Decimal('10.00'),
                'minimum_amount': Decimal('50.00'),
                'usage_limit': 100,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=30),
            },
            {
                'code': 'SAVE20',
                'name': 'Save $20',
                'description': '$20 off orders over $100',
                'type': 'fixed_amount',
                'value': Decimal('20.00'),
                'minimum_amount': Decimal('100.00'),
                'usage_limit': 50,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=15),
            },
        ]
        
        for coupon_data in coupons_data:
            coupon, created = Coupon.objects.get_or_create(
                code=coupon_data['code'],
                defaults=coupon_data
            )
            if created:
                self.stdout.write(f'Created coupon: {coupon.code}')
