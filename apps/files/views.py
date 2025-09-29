from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import HttpResponse, Http404
from django.db.models import Q
from django.utils import timezone
from .models import FileUpload, FileShare, FileAccessLog
from .serializers import (
    FileUploadSerializer, FileUploadCreateSerializer, FileShareSerializer,
    FileAccessLogSerializer, FileDownloadSerializer, FileSearchSerializer
)


class FileUploadListView(generics.ListCreateAPIView):
    """File upload list and create view"""
    serializer_class = FileUploadSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    filter_backends = ['django_filters.rest_framework.DjangoFilterBackend']
    filterset_fields = ['upload_type', 'is_public', 'status']
    ordering_fields = ['created_at', 'file_size', 'download_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return FileUpload.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return FileUploadCreateSerializer
        return FileUploadSerializer


class FileUploadDetailView(generics.RetrieveUpdateDestroyAPIView):
    """File upload detail view"""
    serializer_class = FileUploadSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return FileUpload.objects.filter(user=self.request.user)


class FileShareListView(generics.ListCreateAPIView):
    """File share list and create view"""
    serializer_class = FileShareSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return FileShare.objects.filter(shared_by=self.request.user)


class FileShareDetailView(generics.RetrieveUpdateDestroyAPIView):
    """File share detail view"""
    serializer_class = FileShareSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return FileShare.objects.filter(shared_by=self.request.user)


class FileAccessLogListView(generics.ListAPIView):
    """File access log list view"""
    serializer_class = FileAccessLogSerializer
    permission_classes = [IsAuthenticated]
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return FileAccessLog.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_file(request):
    """File upload endpoint"""
    if 'file' not in request.FILES:
        return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['file']
    upload_type = request.data.get('upload_type', 'other')
    metadata = request.data.get('metadata', {})
    is_public = request.data.get('is_public', False)
    
    # Validate file size (10MB limit)
    if file.size > 10 * 1024 * 1024:
        return Response({'error': 'File size too large'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create file upload
    file_upload = FileUpload.objects.create(
        user=request.user,
        file=file,
        filename=file.name,
        original_filename=file.name,
        upload_type=upload_type,
        file_size=file.size,
        mime_type=file.content_type,
        metadata=metadata,
        is_public=is_public,
        status='completed'
    )
    
    serializer = FileUploadSerializer(file_upload)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def download_file(request, file_id):
    """File download endpoint"""
    try:
        file_upload = FileUpload.objects.get(id=file_id)
    except FileUpload.DoesNotExist:
        raise Http404("File not found")
    
    # Check permissions
    if not file_upload.is_public and file_upload.user != request.user:
        return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
    
    # Log access
    FileAccessLog.objects.create(
        file=file_upload,
        user=request.user if request.user.is_authenticated else None,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        action='download'
    )
    
    # Increment download count
    file_upload.download_count += 1
    file_upload.save()
    
    # Return file
    response = HttpResponse(
        file_upload.file.read(),
        content_type=file_upload.mime_type
    )
    response['Content-Disposition'] = f'attachment; filename="{file_upload.original_filename}"'
    return response


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def download_shared_file(request, share_token):
    """Download shared file endpoint"""
    try:
        file_share = FileShare.objects.get(share_token=share_token, is_active=True)
    except FileShare.DoesNotExist:
        return Response({'error': 'Invalid share link'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if share is expired
    if file_share.is_expired:
        return Response({'error': 'Share link has expired'}, status=status.HTTP_410_GONE)
    
    # Check download limit
    if file_share.is_download_limit_reached:
        return Response({'error': 'Download limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Check password if required
    password = request.GET.get('password')
    if file_share.password and file_share.password != password:
        return Response({'error': 'Password required'}, status=status.HTTP_401_UNAUTHORIZED)
    
    # Log access
    FileAccessLog.objects.create(
        file=file_share.file,
        user=request.user if request.user.is_authenticated else None,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        action='download',
        file_share=file_share
    )
    
    # Increment counters
    file_share.download_count += 1
    file_share.file.download_count += 1
    file_share.save()
    file_share.file.save()
    
    # Return file
    response = HttpResponse(
        file_share.file.file.read(),
        content_type=file_share.file.mime_type
    )
    response['Content-Disposition'] = f'attachment; filename="{file_share.file.original_filename}"'
    return response


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_file_share(request, file_id):
    """Create file share endpoint"""
    try:
        file_upload = FileUpload.objects.get(id=file_id, user=request.user)
    except FileUpload.DoesNotExist:
        return Response({'error': 'File not found'}, status=status.HTTP_404_NOT_FOUND)
    
    password = request.data.get('password')
    max_downloads = request.data.get('max_downloads')
    expires_at = request.data.get('expires_at')
    
    # Parse expiration date
    if expires_at:
        try:
            expires_at = timezone.datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
        except ValueError:
            return Response({'error': 'Invalid expiration date format'}, status=status.HTTP_400_BAD_REQUEST)
    
    file_share = FileShare.objects.create(
        file=file_upload,
        shared_by=request.user,
        password=password,
        max_downloads=max_downloads,
        expires_at=expires_at
    )
    
    serializer = FileShareSerializer(file_share)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def file_search(request):
    """File search endpoint"""
    serializer = FileSearchSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    data = serializer.validated_data
    queryset = FileUpload.objects.filter(user=request.user)
    
    # Text search
    if data.get('query'):
        queryset = queryset.filter(
            Q(original_filename__icontains=data['query']) |
            Q(filename__icontains=data['query'])
        )
    
    # Filter by type
    if data.get('upload_type'):
        queryset = queryset.filter(upload_type=data['upload_type'])
    
    # Filter by public status
    if data.get('is_public') is not None:
        queryset = queryset.filter(is_public=data['is_public'])
    
    # Date filters
    if data.get('date_from'):
        queryset = queryset.filter(created_at__date__gte=data['date_from'])
    if data.get('date_to'):
        queryset = queryset.filter(created_at__date__lte=data['date_to'])
    
    # Sorting
    sort_by = data.get('sort_by', 'created_at')
    sort_order = data.get('sort_order', 'desc')
    order_field = f'{"-" if sort_order == "desc" else ""}{sort_by}'
    queryset = queryset.order_by(order_field)
    
    # Paginate results
    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    paginated_queryset = paginator.paginate_queryset(queryset, request)
    
    serializer = FileUploadSerializer(paginated_queryset, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def file_stats(request):
    """File statistics endpoint"""
    user = request.user
    
    stats = {
        'total_files': user.uploads.count(),
        'total_size': sum(upload.file_size for upload in user.uploads.all()),
        'public_files': user.uploads.filter(is_public=True).count(),
        'private_files': user.uploads.filter(is_public=False).count(),
        'total_downloads': sum(upload.download_count for upload in user.uploads.all()),
        'files_by_type': {},
        'recent_uploads': user.uploads.order_by('-created_at')[:5].count(),
    }
    
    # Files by type
    for upload_type, _ in FileUpload.UPLOAD_TYPES:
        count = user.uploads.filter(upload_type=upload_type).count()
        if count > 0:
            stats['files_by_type'][upload_type] = count
    
    return Response(stats)


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def public_files(request):
    """Public files endpoint"""
    files = FileUpload.objects.filter(is_public=True).order_by('-created_at')[:20]
    serializer = FileUploadSerializer(files, many=True)
    return Response(serializer.data)


def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
