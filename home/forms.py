import re
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class RegistrationForm(forms.Form):
    username = forms.CharField(
        label='Tài khoản',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập tên tài khoản'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'name@example.com'
        })
    )
    password1 = forms.CharField(
        label='Mật khẩu',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập mật khẩu'
        })
    )
    password2 = forms.CharField(
        label='Nhập lại mật khẩu',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Xác nhận lại mật khẩu'
        })
    )

    def clean_password2(self):  
        if 'password1' in self.cleaned_data:
            password1 = self.cleaned_data['password1']
            password2 = self.cleaned_data['password2']
            if password1 == password2 and password1: 
                return password2
        raise forms.ValidationError('Mật khẩu nhập lại không khớp!')

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.search(r'^\w+$', username):
            raise forms.ValidationError('Tên tài khoản không được chứa kí tự đặc biệt!')
        try:
            User.objects.get(username=username)
        except User.DoesNotExist:
            return username
        raise forms.ValidationError('Tài khoản đã tồn tại!')

    def save(self):
        return User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1']
        )


class SocialLinksForm(forms.ModelForm):
    """Form chỉnh sửa các link mạng xã hội."""
    class Meta:
        model = UserProfile
        fields = ['facebook_url', 'twitter_url', 'tiktok_url']
        labels = {
            'facebook_url': 'Facebook',
            'twitter_url':  'Twitter / X',
            'tiktok_url':   'TikTok',
        }
        widgets = {
            'facebook_url': forms.URLInput(attrs={
                'class': 'form-control form-control-sm',
                'placeholder': 'https://facebook.com/your_profile'
            }),
            'twitter_url': forms.URLInput(attrs={
                'class': 'form-control form-control-sm',
                'placeholder': 'https://twitter.com/your_handle'
            }),
            'tiktok_url': forms.URLInput(attrs={
                'class': 'form-control form-control-sm',
                'placeholder': 'https://tiktok.com/@your_handle'
            }),
        }


class AvatarNicknameForm(forms.ModelForm):
    """Form mini: chỉ chỉnh sửa nickname (góc trên trái) và avatar."""
    class Meta:
        model = UserProfile
        fields = ['nickname', 'avatar']
        labels = {
            'nickname': 'Tên hiển thị (góc trên trái)',
            'avatar': 'Ảnh đại diện',
        }
        widgets = {
            'nickname': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập nickname hiển thị ở góc trên trái...'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'd-none',
                'id': 'id_avatar_input',
                'accept': 'image/*',
            }),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'avatar', 'birth_year', 'school', 'bio', 'email', 'phone', 'address']
        labels = {
            'full_name': 'Họ và tên',
            'avatar': 'Ảnh đại diện (Avatar)',
            'birth_year': 'Năm sinh',
            'school': 'Trường học',
            'bio': 'Giới thiệu bản thân',
            'email': 'Email liên hệ',
            'phone': 'Số điện thoại',
            'address': 'Địa chỉ'
        }
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập họ và tên'}),
            'birth_year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ví dụ: 2007'}),
            'school': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ví dụ: Đại học Đông Á'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Một vài nét về bạn...'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ví dụ: 0914204229'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ví dụ: Đà Nẵng, Việt Nam'}),
        }
