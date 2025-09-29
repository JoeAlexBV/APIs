# Django REST API Demo

A Django REST API application that demonstrates core API skills and concepts.

## Features

### Authentication & Authorization
- User registration and login
- Token-based authentication
- Password change functionality
- User profile management
- API key management
- Session tracking

### Product Management
- Product CRUD operations
- Category management
- Product images
- Basic inventory tracking
- Simple search and filtering

### Simple Order Management
- Basic order creation and management
- Order history and statistics
- Simple order status tracking

### File Management
- File upload and download
- File sharing with expiration
- Access control and permissions
- File type categorization
- Download tracking

### Core API Features
- Pagination
- Filtering and searching
- Rate limiting
- API documentation (Swagger/ReDoc)
- Error handling
- Data validation

## API Endpoints

### Authentication (`/api/auth/`)
- `POST /register/` - User registration
- `POST /login/` - User login
- `POST /logout/` - User logout
- `GET /profile/` - Get user profile
- `PUT /profile/update/` - Update user profile
- `POST /password/change/` - Change password
- `GET /sessions/` - Get user sessions
- `GET /api-keys/` - Manage API keys
- `GET /stats/` - User statistics

### Products (`/api/products/`)
- `GET /` - List products
- `POST /` - Create product
- `GET /<id>/` - Get product details
- `PUT /<id>/` - Update product
- `DELETE /<id>/` - Delete product
- `GET /categories/` - List categories
- `GET /featured/` - Featured products
- `GET /stats/` - Product statistics
- `GET /<product_id>/images/` - Product images

### Orders (`/api/orders/`)
- `GET /` - List orders
- `POST /create/` - Create order
- `GET /<id>/` - Get order details
- `GET /history/` - Order history
- `GET /stats/` - Order statistics

### Files (`/api/files/`)
- `GET /` - List files
- `POST /upload/` - Upload file
- `GET /<id>/download/` - Download file
- `POST /<id>/share/` - Create file share
- `GET /shared/<token>/download/` - Download shared file
- `POST /search/` - Search files

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL (optional, defaults to SQLite)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd django-api-demo
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment setup**
   ```bash
   cp env_example.txt .env
   # Edit .env with your settings
   ```

5. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py create_sample_data
   ```

6. **Run the server**
   ```bash
   python manage.py runserver
   ```

## API Documentation

Once the server is running, you can access the API documentation at:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **Schema**: http://localhost:8000/api/schema/

## Testing the API

### Authentication
```bash
# Register a new user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "password_confirm": "testpass123"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

### Products
```bash
# Get products (with authentication)
curl -X GET http://localhost:8000/api/products/ \
  -H "Authorization: Token your-token-here"

# Get featured products
curl -X GET http://localhost:8000/api/products/featured/ \
  -H "Authorization: Token your-token-here"
```

### File Upload
```bash
# Upload a file
curl -X POST http://localhost:8000/api/files/upload/ \
  -H "Authorization: Token your-token-here" \
  -F "file=@example.jpg" \
  -F "upload_type=image"
```

## Simple Order Testing

```bash
# Create an order
curl -X POST http://localhost:8000/api/orders/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token your-token-here" \
  -d '{
    "notes": "Test order",
    "items": [
      {
        "product": 1,
        "quantity": 2,
        "unit_price": 29.99
      }
    ]
  }'
```

## Project Structure

```
django-api-demo/
├── api_demo/                 # Main project settings
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration
│   └── asgi.py              # ASGI configuration
├── apps/                    # Django applications
│   ├── accounts/            # User management
│   ├── products/            # Product management
│   ├── orders/              # Order management
│   └── files/               # File management
├── requirements.txt         # Python dependencies
├── manage.py               # Django management script
└── README.md               # This file
```

## Key Technologies Used

- **Django 4.2** - Web framework
- **Django REST Framework** - API framework
- **PostgreSQL** - Database (optional)
- **Pillow** - Image processing
- **drf-spectacular** - API documentation

## API Skills Demonstrated

1. **RESTful API Design** - Proper HTTP methods and status codes
2. **Authentication & Authorization** - Token-based auth, permissions
3. **Data Validation** - Comprehensive input validation
4. **Error Handling** - Proper error responses
5. **Pagination** - Efficient data pagination
6. **Filtering & Search** - Basic query capabilities
7. **File Handling** - Upload, download, sharing
8. **API Documentation** - Auto-generated docs
9. **Rate Limiting** - Request throttling
10. **CORS Support** - Cross-origin requests
11. **Database Optimization** - Indexes, queries
12. **Testing** - Basic test coverage

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For questions or support, please open an issue in the repository.
