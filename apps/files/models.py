from django.db import models
from django.contrib.auth import get_user_model
import uuid
import os

User = get_user_model()


def upload_to(instance, filename):
    """Generate unique filename for uploads"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('uploads', instance.upload_type, filename)


class FileUpload(models.Model):
    """File upload model"""
    UPLOAD_TYPES = [
        ('document', 'Document'),
        ('image', 'Image'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('archive', 'Archive'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('uploading', 'Uploading'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('processing', 'Processing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploads')
    filename = models.CharField(max_length=255)
    original_filename = models.CharField(max_length=255)
    file = models.FileField(upload_to=upload_to)
    upload_type = models.CharField(max_length=20, choices=UPLOAD_TYPES)
    file_size = models.BigIntegerField()
    mime_type = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploading')
    metadata = models.JSONField(default=dict, blank=True)
    is_public = models.BooleanField(default=False)
    download_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['upload_type']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.original_filename} ({self.user.username})"
    
    @property
    def file_size_human(self):
        """Return human readable file size"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"


class FileShare(models.Model):
    """File sharing with expiration and access control"""
    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='shares')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_files')
    share_token = models.UUIDField(default=uuid.uuid4, unique=True)
    password = models.CharField(max_length=100, blank=True, null=True)
    max_downloads = models.PositiveIntegerField(blank=True, null=True)
    download_count = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Share {self.share_token} - {self.file.original_filename}"
    
    @property
    def is_expired(self):
        from django.utils import timezone
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False
    
    @property
    def is_download_limit_reached(self):
        if self.max_downloads:
            return self.download_count >= self.max_downloads
        return False


class FileAccessLog(models.Model):
    """Track file access for analytics"""
    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='access_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='file_access_logs')
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    action = models.CharField(max_length=20)  # download, view, share, etc.
    file_share = models.ForeignKey(FileShare, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.file.original_filename} - {self.action} - {self.ip_address}"
