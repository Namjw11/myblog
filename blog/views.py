from django.shortcuts import render

# Create your views here.
from django.db.models import Q, F
from django.views.generic import ListView, DetailView
from .models import Post

class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(status="published").select_related("author", "category").prefetch_related("tags")
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_category_id"] = None
        return ctx

class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        return Post.objects.filter(status="published").select_related("author", "category").prefetch_related("tags")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # 浏览量 +1（F 表达式避免并发写丢）
        Post.objects.filter(pk=obj.pk).update(view_count=F("view_count") + 1)
        obj.refresh_from_db(fields=["view_count"])
        return obj


from .models import Category

class CategoryView(PostListView):
    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(category_id=self.kwargs["category_id"])

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_category_id"] = self.kwargs["category_id"]
        return ctx

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_category"] = Category.objects.get(id=self.kwargs["category_id"])
        return ctx

class TagView(PostListView):
    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(tags__id=self.kwargs["tag_id"])


class SearchView(PostListView):
    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if not q:
            return qs.none()
        return qs.filter(Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(content__icontains=q))

from django.db.models import Count
from .models import Category

class CategoryListView(ListView):
    model = Category
    template_name = "blog/category_list.html"
    context_object_name = "categories"

    def get_queryset(self):
        # 统计每个分类下已发布文章数
        return (
            Category.objects
            .annotate(post_count=Count("post", filter=Q(post__status="published")))
            .order_by("-post_count", "name")
        )