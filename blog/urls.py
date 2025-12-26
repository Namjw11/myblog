from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.PostListView.as_view(), name="post_list"),
    path("post/<slug:slug>/", views.PostDetailView.as_view(), name="post_detail"),

    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("category/<int:category_id>/", views.CategoryView.as_view(), name="category"),

    path("tag/<int:tag_id>/", views.TagView.as_view(), name="tag"),
    path("search/", views.SearchView.as_view(), name="search"),
]