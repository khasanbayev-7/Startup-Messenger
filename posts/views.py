from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Post, Media
from .serializers import PostSerializer
from rest_framework.parsers import MultiPartParser, FormParser
import uuid
from django.conf import settings
import boto3

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def upload(self, request):
        # Simple example: upload files server-side to MinIO via boto3
        files = request.FILES.getlist("files")
        s3 = boto3.client(
            "s3",
            endpoint_url=settings.AWS_S3_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        uploaded = []
        for f in files:
            key = f"posts/{uuid.uuid4().hex}_{f.name}"
            s3.upload_fileobj(f, settings.AWS_STORAGE_BUCKET_NAME, key)
            url = f"{settings.AWS_S3_ENDPOINT_URL}/{settings.AWS_STORAGE_BUCKET_NAME}/{key}"
            uploaded.append({"url": url, "key": key})
        return Response({"uploaded": uploaded}, status=status.HTTP_201_CREATED)
