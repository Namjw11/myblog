from django.db.models import Count, Q
from .models import Category, Tag, Post

def blog_globals(request):
    categories = (
        Category.objects
        .annotate(post_count=Count("post", filter=Q(post__status="published")))
        .order_by("-post_count", "name")
    )

    recent_posts = (
        Post.objects.filter(status="published")
        .select_related("author", "category")
        .order_by("-created_at")[:5]
    )

    tags = (
        Tag.objects
        .annotate(post_count=Count("post", filter=Q(post__status="published")))
        .order_by("-post_count", "name")[:20]
    )

    return {
        "nav_categories": categories,   # 顶部导航用
        "sidebar_recent_posts": recent_posts,  # 侧边栏用
        "sidebar_tags": tags,           # 侧边栏用
    }
