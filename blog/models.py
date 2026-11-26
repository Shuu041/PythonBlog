from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.urls import reverse

# Create your models here.
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=20, default='#e67e22')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


DEFAULT_TAGS = [
    ("Máy tính", "#f1c40f"),
    ("Đời sống", "#27ae60"),
    ("Việc làm", "#2980b9"),
    ("Photograph", "#8e44ad"),
    ("Tip & Trick", "#e74c3c"),
]

CUSTOM_TAG_COLORS = [
    "#e67e22", "#16a085", "#d35400", "#c0392b",
    "#2c3e50", "#1abc9c", "#3498db", "#9b59b6",
]


def ensure_default_tags():
    """Đảm bảo các thẻ mặc định luôn tồn tại trong DB."""
    for name, color in DEFAULT_TAGS:
        Tag.objects.get_or_create(name=name, defaults={'color': color})


class Post(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField(blank=True, default='')
    date = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(null=True, blank=True)
    audio = models.FileField(upload_to='media/music', null=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    description = models.TextField(blank=True, default='')
    content = models.TextField(blank=True, default='')
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)
    tags = models.ManyToManyField(Tag, related_name='posts', blank=True)

    def total_likes(self):
        return self.likes.count()

    def get_absolute_url(self):
        return reverse('blog')

    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100, default='Khách')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.name} on {self.post.title}"
