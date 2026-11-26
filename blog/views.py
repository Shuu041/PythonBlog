from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.http import require_POST
from .models import Post, Comment, Tag, ensure_default_tags, CUSTOM_TAG_COLORS
from .forms import BlogPostForm


def _attach_new_tags(post, raw_new_tags):
    """Tạo (nếu chưa có) và gắn các thẻ mới người dùng tự nhập vào bài viết."""
    if not raw_new_tags:
        return
    for raw_name in raw_new_tags.split(','):
        tag_name = raw_name.strip()
        if not tag_name:
            continue
        existing = Tag.objects.filter(name__iexact=tag_name).first()
        if existing:
            post.tags.add(existing)
        else:
            color = CUSTOM_TAG_COLORS[sum(ord(c) for c in tag_name) % len(CUSTOM_TAG_COLORS)]
            new_tag = Tag.objects.create(name=tag_name[:50], color=color)
            post.tags.add(new_tag)


def list(request):
    return redirect('/home/blog/')


def post_detail(request, id):
    post = get_object_or_404(Post, id=id)
    comments = post.comments.all()
    is_liked = False
    if request.user.is_authenticated:
        is_liked = post.likes.filter(id=request.user.id).exists()
    
    return render(request, "post.html", {
        "post": post,
        "comments": comments,
        "is_liked": is_liked,
        "total_likes": post.total_likes(),
    })


@login_required(login_url='login')
@require_POST
def like_post(request, id):
    post = get_object_or_404(Post, id=id)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    
    # Hỗ trợ cả AJAX fetch lẫn Form POST thông thường
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'total_likes': post.total_likes()
        })
    return redirect('post_detail', id=id)


@require_POST
def add_comment(request, id):
    post = get_object_or_404(Post, id=id)
    content = request.POST.get('content', '').strip()
    
    if content:
        if request.user.is_authenticated:
            name = request.user.get_full_name() or request.user.username
            Comment.objects.create(
                post=post,
                user=request.user,
                name=name,
                content=content
            )
        else:
            name = request.POST.get('name', '').strip() or 'Khách'
            Comment.objects.create(
                post=post,
                name=name,
                content=content
            )
    else:
        messages.error(request, "Nội dung bình luận không được để trống!")
        
    return redirect('post_detail', id=id)


@login_required(login_url='login')
def add_blogs(request):
    ensure_default_tags()
    if request.method == "POST":
        form = BlogPostForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            blogpost = form.save(commit=False)
            blogpost.author = request.user
            blogpost.save()
            form.save_m2m()
            _attach_new_tags(blogpost, form.cleaned_data.get('new_tags'))
            messages.success(request, "Đã thêm bài viết thành công!")
            return redirect('post_detail', id=blogpost.id)
    else:
        form = BlogPostForm()

    return render(request, "blog/add_blog.html", {'form': form, 'is_edit': False})


@login_required(login_url='login')
def edit_post(request, id):
    ensure_default_tags()
    post = get_object_or_404(Post, id=id)
    # Chỉ tác giả hoặc admin (superuser) mới được sửa bài viết
    if post.author != request.user and not request.user.is_superuser:
        messages.error(request, "Bạn không có quyền chỉnh sửa bài viết này!")
        return redirect('post_detail', id=id)
    if request.method == "POST":
        form = BlogPostForm(data=request.POST, files=request.FILES, instance=post)
        if form.is_valid():
            form.save()
            _attach_new_tags(post, form.cleaned_data.get('new_tags'))
            messages.success(request, "Bài viết đã được cập nhật thành công!")
            return redirect('post_detail', id=post.id)
    else:
        form = BlogPostForm(instance=post)
    return render(request, "blog/add_blog.html", {'form': form, 'obj': post, 'is_edit': True})
