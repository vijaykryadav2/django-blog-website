from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, PostForm, SignUpForm
from .models import Category, Post


def _categories_with_counts():
    return Category.objects.annotate(
        post_count=Count("posts", filter=Q(posts__status=Post.STATUS_PUBLISHED))
    )


def post_list(request):
    """Display published blog posts with search and pagination."""
    query = request.GET.get("q", "").strip()
    posts_qs = (
        Post.objects.filter(status=Post.STATUS_PUBLISHED)
        .select_related("author", "category")
        .annotate(
            comment_count=Count("comments", filter=Q(comments__is_approved=True))
        )
        .order_by("-created_at")
    )
    if query:
        posts_qs = posts_qs.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(content__icontains=query)
        )

    paginator = Paginator(posts_qs, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "categories": _categories_with_counts(),
        "query": query,
    }
    return render(request, "blog/post_list.html", context)


def category_posts(request, slug):
    """Display published posts filtered by category."""
    category = get_object_or_404(Category, slug=slug)
    posts_qs = (
        Post.objects.filter(category=category, status=Post.STATUS_PUBLISHED)
        .select_related("author", "category")
        .annotate(
            comment_count=Count("comments", filter=Q(comments__is_approved=True))
        )
        .order_by("-created_at")
    )
    paginator = Paginator(posts_qs, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "category": category,
        "page_obj": page_obj,
        "categories": _categories_with_counts(),
    }
    return render(request, "blog/category_posts.html", context)


def post_detail(request, slug):
    """Display a single post and handle comment submissions."""
    post = get_object_or_404(
        Post.objects.select_related("author", "category"), slug=slug
    )
    if post.status != Post.STATUS_PUBLISHED:
        if not (
            request.user.is_authenticated
            and (request.user == post.author or request.user.is_staff)
        ):
            raise Http404("Post not found")

    comments = post.comments.filter(is_approved=True)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            messages.success(request, "Your comment has been posted.")
            return redirect("blog:post_detail", slug=post.slug)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "author_name": request.user.get_full_name() or request.user.username,
                "author_email": request.user.email,
            }
        form = CommentForm(initial=initial)

    context = {
        "post": post,
        "comments": comments,
        "form": form,
        "categories": _categories_with_counts(),
    }
    return render(request, "blog/post_detail.html", context)


@login_required
def my_posts(request):
    """List posts created by the logged-in user (including drafts)."""
    posts = (
        Post.objects.filter(author=request.user)
        .select_related("category")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at")
    )
    return render(
        request,
        "blog/my_posts.html",
        {"posts": posts, "categories": _categories_with_counts()},
    )


@login_required
def post_create(request):
    """Create a new blog post."""
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Blog post created successfully!")
            return redirect("blog:post_detail", slug=post.slug)
    else:
        form = PostForm()

    return render(
        request,
        "blog/post_form.html",
        {"form": form, "title": "Create New Post", "submit_label": "Publish Post"},
    )


@login_required
def post_update(request, slug):
    """Update an existing blog post owned by the user."""
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_staff:
        raise PermissionDenied("You do not have permission to edit this post.")

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect("blog:post_detail", slug=post.slug)
    else:
        form = PostForm(instance=post)

    return render(
        request,
        "blog/post_form.html",
        {"form": form, "post": post, "title": "Edit Post", "submit_label": "Save Changes"},
    )


@login_required
def post_delete(request, slug):
    """Delete a blog post owned by the user."""
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_staff:
        raise PermissionDenied("You do not have permission to delete this post.")

    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("blog:post_list")

    return render(request, "blog/post_confirm_delete.html", {"post": post})


def register_view(request):
    """Register a new author account."""
    if request.user.is_authenticated:
        return redirect("blog:post_list")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome to the blog.")
            return redirect("blog:post_list")
    else:
        form = SignUpForm()

    return render(request, "blog/register.html", {"form": form})
