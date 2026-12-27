from django.contrib import admin

from .models import Category, Comment, Post


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ("author_name", "author_email", "body", "is_approved", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "created_at")
    list_filter = ("status", "category", "created_at")
    search_fields = ("title", "summary", "content", "author__username")
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ("author",)
    date_hierarchy = "created_at"
    inlines = [CommentInline]
    actions = ["make_published", "make_draft"]

    @admin.action(description="Mark selected posts as published")
    def make_published(self, request, queryset):
        queryset.update(status=Post.STATUS_PUBLISHED)

    @admin.action(description="Mark selected posts as draft")
    def make_draft(self, request, queryset):
        queryset.update(status=Post.STATUS_DRAFT)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author_name", "post", "is_approved", "created_at")
    list_filter = ("is_approved", "created_at")
    search_fields = ("author_name", "author_email", "body", "post__title")
    actions = ["approve_comments", "hide_comments"]

    @admin.action(description="Approve selected comments")
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Hide selected comments")
    def hide_comments(self, request, queryset):
        queryset.update(is_approved=False)


admin.site.site_header = "Django Blog Admin Panel"
admin.site.site_title = "Blog Admin"
admin.site.index_title = "Manage Posts, Categories & Comments"
