from django.contrib import admin
from .models import FileUpload, FileShare, FileAccessLog


@admin.register(FileUpload)
class FileUploadAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'user', 'upload_type', 'file_size_human', 'is_public', 'status', 'created_at')
    list_filter = ('upload_type', 'is_public', 'status', 'created_at')
    search_fields = ('original_filename', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'filename', 'file_size', 'mime_type', 'download_count', 'created_at', 'updated_at')


@admin.register(FileShare)
class FileShareAdmin(admin.ModelAdmin):
    list_display = ('file', 'shared_by', 'share_token', 'is_active', 'download_count', 'expires_at', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('file__original_filename', 'shared_by__username', 'share_token')
    ordering = ('-created_at',)
    readonly_fields = ('share_token', 'download_count', 'created_at')


@admin.register(FileAccessLog)
class FileAccessLogAdmin(admin.ModelAdmin):
    list_display = ('file', 'user', 'action', 'ip_address', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('file__original_filename', 'user__username', 'ip_address')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
