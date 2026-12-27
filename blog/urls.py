from django.urls import path

from . import views

app_name = "blog"

urlpatterns = [
    path("", views.post_list, name="post_list"),
    path("category/<slug:slug>/", views.category_posts, name="category_posts"),
    path("my-posts/", views.my_posts, name="my_posts"),
    path("post/new/", views.post_create, name="post_create"),
    path("post/<slug:slug>/", views.post_detail, name="post_detail"),
    path("post/<slug:slug>/edit/", views.post_update, name="post_update"),
    path("post/<slug:slug>/delete/", views.post_delete, name="post_delete"),
    path("register/", views.register_view, name="register"),
]
