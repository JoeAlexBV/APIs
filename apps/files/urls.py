from django.urls import path
from . import views

urlpatterns = [
    # File upload endpoints
    path('', views.FileUploadListView.as_view(), name='file-upload-list'),
    path('upload/', views.upload_file, name='file-upload'),
    path('<uuid:pk>/', views.FileUploadDetailView.as_view(), name='file-upload-detail'),
    path('<uuid:file_id>/download/', views.download_file, name='file-download'),
    path('<uuid:file_id>/share/', views.create_file_share, name='create-file-share'),
    
    # File sharing
    path('shares/', views.FileShareListView.as_view(), name='file-share-list'),
    path('shares/<int:pk>/', views.FileShareDetailView.as_view(), name='file-share-detail'),
    path('shared/<uuid:share_token>/download/', views.download_shared_file, name='download-shared-file'),
    
    # File access logs
    path('access-logs/', views.FileAccessLogListView.as_view(), name='file-access-log-list'),
    
    # Utility endpoints
    path('search/', views.file_search, name='file-search'),
    path('stats/', views.file_stats, name='file-stats'),
    path('public/', views.public_files, name='public-files'),
]
