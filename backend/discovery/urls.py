from django.urls import path

from .views import HotPostsView, SearchView


urlpatterns = [
    path("hot/", HotPostsView.as_view(), name="discovery-hot"),
    path("search/", SearchView.as_view(), name="discovery-search"),
]

