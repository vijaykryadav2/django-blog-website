from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Category, Comment, Post

User = get_user_model()


class BlogModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="Password123!")
        self.category = Category.objects.create(name="Python Tips")

    def test_slug_generation_is_unique(self):
        p1 = Post.objects.create(
            title="Hello Django", author=self.user, category=self.category, content="Body 1"
        )
        p2 = Post.objects.create(
            title="Hello Django", author=self.user, category=self.category, content="Body 2"
        )
        self.assertEqual(p1.slug, "hello-django")
        self.assertNotEqual(p1.slug, p2.slug)
        self.assertTrue(p2.slug.startswith("hello-django-"))

    def test_category_slug_auto_created(self):
        self.assertEqual(self.category.slug, "python-tips")


class BlogViewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(
            username="vijay", email="vy@example.com", password="Password123!"
        )
        self.other_user = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.category = Category.objects.create(name="Django")
        self.published_post = Post.objects.create(
            title="Django Models Guide",
            author=self.author,
            category=self.category,
            summary="Learn Django ORM models.",
            content="Detailed guide on Django models and migrations.",
            status=Post.STATUS_PUBLISHED,
        )
        self.draft_post = Post.objects.create(
            title="Secret Draft Post",
            author=self.author,
            category=self.category,
            content="Draft content not yet public.",
            status=Post.STATUS_DRAFT,
        )

    def test_post_list_shows_only_published_posts(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published_post.title)
        self.assertNotContains(response, self.draft_post.title)

    def test_search_filters_posts(self):
        response = self.client.get(reverse("blog:post_list"), {"q": "ORM"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published_post.title)

        empty_response = self.client.get(reverse("blog:post_list"), {"q": "nonexistentxyz"})
        self.assertNotContains(empty_response, self.published_post.title)

    def test_category_view_filters_by_category(self):
        response = self.client.get(
            reverse("blog:category_posts", kwargs={"slug": self.category.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published_post.title)

    def test_draft_post_hidden_from_anonymous_and_other_users(self):
        url = reverse("blog:post_detail", kwargs={"slug": self.draft_post.slug})
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_comment_submission_on_post_detail(self):
        url = reverse("blog:post_detail", kwargs={"slug": self.published_post.slug})
        response = self.client.post(
            url,
            {
                "author_name": "Reader One",
                "author_email": "reader@example.com",
                "body": "Great tutorial!",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Great tutorial!")
        self.assertEqual(Comment.objects.filter(post=self.published_post).count(), 1)

    def test_authenticated_author_can_create_edit_and_delete_post(self):
        self.client.force_login(self.author)
        create_resp = self.client.post(
            reverse("blog:post_create"),
            {
                "title": "New Blog Article",
                "category": self.category.pk,
                "summary": "Short summary",
                "content": "Full body content of the new article.",
                "status": Post.STATUS_PUBLISHED,
            },
        )
        self.assertEqual(create_resp.status_code, 302)
        new_post = Post.objects.get(title="New Blog Article")

        # Edit post
        edit_resp = self.client.post(
            reverse("blog:post_update", kwargs={"slug": new_post.slug}),
            {
                "title": "Updated Blog Article",
                "category": self.category.pk,
                "summary": "Updated summary",
                "content": "Updated body content.",
                "status": Post.STATUS_PUBLISHED,
            },
        )
        self.assertEqual(edit_resp.status_code, 302)
        new_post.refresh_from_db()
        self.assertEqual(new_post.title, "Updated Blog Article")

        # Other user cannot edit or delete
        self.client.force_login(self.other_user)
        self.assertEqual(
            self.client.get(
                reverse("blog:post_update", kwargs={"slug": new_post.slug})
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                reverse("blog:post_delete", kwargs={"slug": new_post.slug})
            ).status_code,
            403,
        )

        # Owner can delete
        self.client.force_login(self.author)
        del_resp = self.client.post(
            reverse("blog:post_delete", kwargs={"slug": new_post.slug})
        )
        self.assertEqual(del_resp.status_code, 302)
        self.assertFalse(Post.objects.filter(pk=new_post.pk).exists())
