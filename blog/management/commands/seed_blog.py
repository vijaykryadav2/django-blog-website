from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from blog.models import Category, Comment, Post

User = get_user_model()


class Command(BaseCommand):
    help = "Seed sample categories, blog posts, and comments for local development."

    def handle(self, *args, **options):
        author, _ = User.objects.get_or_create(
            username="vijay",
            defaults={
                "email": "vy577136@gmail.com",
                "first_name": "Vijay",
                "last_name": "Yadav",
                "is_staff": True,
            },
        )
        if not author.has_usable_password():
            author.set_password("DemoPass123!")
            author.save()

        categories_data = [
            ("Django", "Guides on Django models, views, templates, forms, and ORM."),
            ("Python", "Core Python tips, standard library modules, and best practices."),
            ("Backend", "REST APIs, relational databases, and backend architecture."),
        ]
        categories = {}
        for name, desc in categories_data:
            cat, _ = Category.objects.get_or_create(name=name, defaults={"description": desc})
            categories[name] = cat

        posts_data = [
            {
                "title": "Getting Started with Django MTV Architecture",
                "category": categories["Django"],
                "summary": "Understand how Models, Templates, and Views work together in Django.",
                "content": (
                    "Django follows the Model-Template-View (MTV) pattern.\n\n"
                    "Models define your database schema cleanly in Python classes. "
                    "Views fetch data and process HTTP requests, while Templates render "
                    "dynamic HTML responses using Django's template engine."
                ),
            },
            {
                "title": "Validating User Input with Django Forms",
                "category": categories["Django"],
                "summary": "Build secure HTML forms with ModelForm and custom clean methods.",
                "content": (
                    "Django Forms handle HTML rendering, CSRF protection, and server-side "
                    "validation automatically.\n\n"
                    "Using ModelForm lets you map form fields directly to database models "
                    "while adding custom clean_<field> validation logic."
                ),
            },
            {
                "title": "Designing Clean Relational Schemas in SQL",
                "category": categories["Backend"],
                "summary": "Practical tips for foreign keys, indexes, and query optimization.",
                "content": (
                    "Well-structured foreign keys and select_related/prefetch_related queries "
                    "keep Django apps fast and maintainable as your dataset grows."
                ),
            },
        ]

        for item in posts_data:
            post, created = Post.objects.get_or_create(
                title=item["title"],
                defaults={
                    "author": author,
                    "category": item["category"],
                    "summary": item["summary"],
                    "content": item["content"],
                    "status": Post.STATUS_PUBLISHED,
                },
            )
            if created:
                Comment.objects.create(
                    post=post,
                    author_name="Aarav Sharma",
                    author_email="aarav@example.com",
                    body="Very clear explanation! Thanks for sharing.",
                )

        self.stdout.write(self.style.SUCCESS("Sample blog data seeded successfully."))
