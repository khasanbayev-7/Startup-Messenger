from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    avatar = models.URLField(blank=True, null=True)
    bio = models.TextField(blank=True)
    # username, email, password inherited
