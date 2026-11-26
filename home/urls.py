from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('edit-contact/', views.edit_contact, name='edit_contact'),
    path('edit-avatar/', views.edit_avatar, name='edit_avatar'),
    path('edit-social/', views.edit_social, name='edit_social'),
    path('blog/', views.blog, name='blog'),
    path('delete/<int:id>/', views.delete_post, name='delete_post'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register, name='register'),
    path("login/", views.Login, name="login"),
    path("login/google/", views.login_google, name="login_google"),
    path("login/google/callback/", views.google_callback, name="google_callback"),
    path("logout/", views.Logout, name="logout"),
]
