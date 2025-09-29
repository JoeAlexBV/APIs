from django.urls import path
from . import views

urlpatterns = [
    # Authentication endpoints
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('logout/', views.UserLogoutView.as_view(), name='user-logout'),
    
    # User profile endpoints
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/update/', views.UserUpdateView.as_view(), name='user-update'),
    path('profile/detail/', views.UserProfileDetailView.as_view(), name='user-profile-detail'),
    path('password/change/', views.PasswordChangeView.as_view(), name='password-change'),
    path('verify-email/', views.verify_email, name='verify-email'),
    
    # Session management
    path('sessions/', views.UserSessionListView.as_view(), name='user-sessions'),
    path('sessions/<int:pk>/', views.UserSessionDeleteView.as_view(), name='user-session-delete'),
    
    # API Key management
    path('api-keys/', views.APIKeyListView.as_view(), name='api-keys'),
    path('api-keys/<int:pk>/', views.APIKeyDetailView.as_view(), name='api-key-detail'),
    
    # Utility endpoints
    path('stats/', views.user_stats, name='user-stats'),
    path('search/', views.search_users, name='search-users'),
]
