from django.urls import path
from . import views

urlpatterns = [
    path("", views.list, name="blog_list"),
    path("<int:id>/", views.post_detail, name="post_detail"),
    path("<int:id>/like/", views.like_post, name="like_post"),
    path("<int:id>/comment/", views.add_comment, name="add_comment"),
    path("add_blog/", views.add_blogs, name="add_blog"),
    path("edit/<int:id>/", views.edit_post, name="edit_post"),
]
