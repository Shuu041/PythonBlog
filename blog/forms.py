from django import forms
from .models import Post, Tag

class BlogPostForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Thẻ bài viết (Tags)'
    )
    new_tags = forms.CharField(
        required=False,
        label='Thêm thẻ mới',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập tên thẻ mới, cách nhau bằng dấu phẩy (VD: Review, Gaming)'
        })
    )

    class Meta:
        model = Post
        fields = ('title', 'description', 'content', 'image', 'audio', 'tags')
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Title of the Blog'}),
            'description': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Copy the title with no space and a hyphen in between'}),
            'content': forms.Textarea(attrs={'class':'form-control', 'placeholder':'Content of the Blog'}),
        }
