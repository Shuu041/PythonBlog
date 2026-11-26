from django.db import models
from django.contrib.auth.models import User


class Post(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', null=True, blank=True)
    nickname = models.CharField(max_length=100, blank=True, default='')
    full_name = models.CharField(max_length=150, default="Nguyễn Anh Kiệt")
    birth_year = models.CharField(max_length=10, default="2007")
    school = models.CharField(max_length=200, default="Đại học Đông Á")
    bio = models.TextField(blank=True, default="Lập trình viên đam mê công nghệ.")
    email = models.EmailField(default="nguyenanhkiethtg@gmail.com")
    phone = models.CharField(max_length=20, default="0914204229")
    address = models.CharField(max_length=200, blank=True, default="Đà Nẵng, Việt Nam")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    # Mạng xã hội
    facebook_url = models.URLField(max_length=300, blank=True, default='')
    twitter_url  = models.URLField(max_length=300, blank=True, default='')
    tiktok_url   = models.URLField(max_length=300, blank=True, default='')

    def __str__(self):
        return self.full_name

