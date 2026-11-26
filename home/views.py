import os
import requests
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.core.paginator import Paginator

from blog.models import Post, Tag, ensure_default_tags
from .models import UserProfile
from .forms import RegistrationForm, UserProfileForm, AvatarNicknameForm, SocialLinksForm


def get_user_profile(user):
    if user and user.is_authenticated:
        profile, created = UserProfile.objects.get_or_create(user=user)
        return profile
    profile = UserProfile.objects.first()
    if not profile:
        profile = UserProfile.objects.create()
    return profile


def index(request):
    profile = get_user_profile(request.user)
    return render(request, 'page/home.html', {'profile': profile})


def contact(request):
    profile = get_user_profile(request.user)
    return render(request, 'page/contact.html', {'profile': profile})


@login_required(login_url='login')
def edit_profile(request):
    profile = get_user_profile(request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Cập nhật thông tin thành công!")
            return redirect('index')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'page/edit_profile.html', {
        'form': form,
        'profile': profile,
        'page_title': 'Chỉnh sửa thông tin cá nhân',
        'back_url': 'index'
    })


@login_required(login_url='login')
def edit_contact(request):
    profile = get_user_profile(request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Cập nhật thông tin liên hệ thành công!")
            return redirect('contact')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'page/edit_profile.html', {
        'form': form,
        'profile': profile,
        'page_title': 'Chỉnh sửa thông tin liên hệ',
        'back_url': 'contact'
    })


def blog(request):
    ensure_default_tags()
    all_tags = Tag.objects.all()
    selected_tag = request.GET.get('tag', '').strip()

    posts = Post.objects.all().prefetch_related('tags', 'author__profile').order_by('-date')
    if selected_tag:
        posts = posts.filter(tags__id=selected_tag).distinct()

    paginator = Paginator(posts, 22)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    elided_page_range = paginator.get_elided_page_range(
        number=page_obj.number, on_each_side=2, on_ends=1
    )

    return render(request, 'page/blog.html', {
        'Posts': page_obj,
        'page_obj': page_obj,
        'elided_page_range': elided_page_range,
        'all_tags': all_tags,
        'selected_tag': selected_tag,
    })


@login_required
@require_POST
def delete_post(request, id):
    post = get_object_or_404(Post, id=id)
    if post.author != request.user and not request.user.is_superuser:
        messages.error(request, "Bạn không có quyền xóa bài viết này!")
        return redirect('post_detail', id=id)
    post.delete()
    messages.success(request, "Bài viết đã được xóa.")
    return redirect('blog')


@login_required(login_url='login')
def edit_social(request):
    """View chỉnh sửa các link mạng xã hội."""
    profile = get_user_profile(request.user)
    if request.method == 'POST':
        form = SocialLinksForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Cập nhật link mạng xã hội thành công!")
            return redirect('index')
    else:
        form = SocialLinksForm(instance=profile)
    return render(request, 'page/edit_social.html', {
        'form': form,
        'profile': profile,
    })


@login_required(login_url='login')
def edit_avatar(request):
    """View mini: chỉ cho phép đổi nickname và avatar."""
    profile = get_user_profile(request.user)
    if request.method == 'POST':
        form = AvatarNicknameForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Cập nhật thành công!")
            return redirect('index')
    else:
        form = AvatarNicknameForm(instance=profile)
    return render(request, 'page/edit_avatar.html', {
        'form': form,
        'profile': profile,
    })


def register(request):
    form = RegistrationForm()
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Đăng ký thành công! Hãy đăng nhập.")
            return HttpResponseRedirect('/home/login/')
    return render(request, 'page/register.html', {'form': form})


def Login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            next_url = request.POST.get('next') or '/home/'
            return HttpResponseRedirect(next_url)
        else:
            messages.error(request, "Tên tài khoản hoặc mật khẩu không chính xác!")
            return render(request, 'page/login.html')
    return render(request, "page/login.html")


def _get_google_redirect_uri(request):
    """Luôn ưu tiên domain production cố định trên Vercel để khớp Google OAuth Console."""
    prod_host = os.environ.get('VERCEL_PROJECT_PRODUCTION_URL', '').strip()
    if prod_host:
        return f"https://{prod_host}{reverse('google_callback')}"
    return request.build_absolute_uri(reverse('google_callback'))


def login_google(request):
    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '').strip()
    if not client_id:
        messages.error(request, "Chưa thiết lập GOOGLE_CLIENT_ID! Vui lòng cấu hình Client ID từ Google Cloud Console trong settings.py.")
        return redirect('login')

    redirect_uri = _get_google_redirect_uri(request)
    google_auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={client_id}&"
        f"redirect_uri={redirect_uri}&"
        f"response_type=code&"
        f"scope=openid%20email%20profile"
    )
    return HttpResponseRedirect(google_auth_url)


def google_callback(request):
    code = request.GET.get('code')
    error = request.GET.get('error')

    if error or not code:
        messages.error(request, f"Đăng nhập Google thất bại: {error or 'Không nhận được mã xác thực'}")
        return redirect('login')

    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '').strip()
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', '').strip()
    redirect_uri = _get_google_redirect_uri(request)

    token_url = "https://oauth2.googleapis.com/token"
    data = {
        'code': code,
        'client_id': client_id,
        'client_secret': client_secret,
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code'
    }

    try:
        token_resp = requests.post(token_url, data=data, timeout=10)
        token_json = token_resp.json()
        access_token = token_json.get('access_token')

        if not access_token:
            messages.error(request, "Không thể lấy thông tin xác thực từ Google!")
            return redirect('login')

        user_info_resp = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {access_token}'},
            timeout=10
        )
        user_info = user_info_resp.json()
        email = user_info.get('email')
        username = email.split('@')[0] if email else f"google_{user_info.get('id', 'user')}"

        if not email:
            messages.error(request, "Không thể lấy email từ tài khoản Google.")
            return redirect('login')

        user = User.objects.filter(email=email).first()
        if not user:
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=user_info.get('given_name', ''),
                last_name=user_info.get('family_name', '')
            )

        login(request, user)
        return redirect('index')

    except Exception as e:
        messages.error(request, f"Lỗi trong quá trình đăng nhập Google: {str(e)}")
        return redirect('login')


def Logout(request):
    logout(request)
    return render(request, 'page/logout.html')
