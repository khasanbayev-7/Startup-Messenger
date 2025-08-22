from rest_framework import serializers
from .models import Post, Media, Like, Comment
from django.conf import settings
User = settings.AUTH_USER_MODEL

class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = ["id", "url", "media_type", "created_at"]

class PostSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()
    medias = MediaSerializer(many=True, read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ["id", "author", "caption", "medias", "likes_count", "comments_count", "created_at"]

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_comments_count(self, obj):
        return obj.comments.count()
