from rest_framework import serializers
from .models import FileUpload, FileShare, FileAccessLog


class FileUploadSerializer(serializers.ModelSerializer):
    """File upload serializer"""
    file_size_human = serializers.ReadOnlyField()
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = FileUpload
        fields = '__all__'
        read_only_fields = ('user', 'file_size', 'mime_type', 'status', 'download_count', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class FileUploadCreateSerializer(serializers.ModelSerializer):
    """File upload creation serializer"""
    class Meta:
        model = FileUpload
        fields = ('file', 'upload_type', 'metadata', 'is_public')
    
    def create(self, validated_data):
        file = validated_data['file']
        validated_data['user'] = self.context['request'].user
        validated_data['filename'] = file.name
        validated_data['original_filename'] = file.name
        validated_data['file_size'] = file.size
        validated_data['mime_type'] = file.content_type
        validated_data['status'] = 'completed'
        
        return super().create(validated_data)


class FileShareSerializer(serializers.ModelSerializer):
    """File share serializer"""
    file_name = serializers.CharField(source='file.original_filename', read_only=True)
    file_size = serializers.IntegerField(source='file.file_size', read_only=True)
    is_expired = serializers.ReadOnlyField()
    is_download_limit_reached = serializers.ReadOnlyField()
    
    class Meta:
        model = FileShare
        fields = '__all__'
        read_only_fields = ('file', 'shared_by', 'share_token', 'download_count', 'created_at')
    
    def create(self, validated_data):
        validated_data['shared_by'] = self.context['request'].user
        return super().create(validated_data)


class FileAccessLogSerializer(serializers.ModelSerializer):
    """File access log serializer"""
    file_name = serializers.CharField(source='file.original_filename', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = FileAccessLog
        fields = '__all__'
        read_only_fields = ('created_at',)


class FileDownloadSerializer(serializers.Serializer):
    """File download serializer"""
    share_token = serializers.UUIDField(required=False)
    password = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, attrs):
        share_token = attrs.get('share_token')
        password = attrs.get('password')
        
        if share_token:
            try:
                file_share = FileShare.objects.get(share_token=share_token, is_active=True)
                if file_share.is_expired:
                    raise serializers.ValidationError('File share has expired')
                if file_share.is_download_limit_reached:
                    raise serializers.ValidationError('Download limit reached')
                if file_share.password and file_share.password != password:
                    raise serializers.ValidationError('Invalid password')
                attrs['file_share'] = file_share
            except FileShare.DoesNotExist:
                raise serializers.ValidationError('Invalid share token')
        
        return attrs


class FileSearchSerializer(serializers.Serializer):
    """File search serializer"""
    query = serializers.CharField(max_length=200, required=False)
    upload_type = serializers.ChoiceField(
        choices=FileUpload.UPLOAD_TYPES,
        required=False
    )
    is_public = serializers.BooleanField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    sort_by = serializers.ChoiceField(
        choices=[
            ('filename', 'Filename'),
            ('file_size', 'File Size'),
            ('created_at', 'Upload Date'),
            ('download_count', 'Download Count'),
        ],
        default='created_at'
    )
    sort_order = serializers.ChoiceField(
        choices=[('asc', 'Ascending'), ('desc', 'Descending')],
        default='desc'
    )
