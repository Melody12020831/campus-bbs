from django.core.cache import cache
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import HotPostSerializer, SearchPostSerializer
from .utils import (
    HOT_POSTS_CACHE_TTL,
    DiscoveryDependencyUnavailableError,
    annotate_hot_counts,
    apply_author_filter,
    apply_board_or_category_filter,
    apply_search_backend,
    apply_time_filters,
    attach_hot_scores,
    get_post_model,
    hot_period_since,
    hot_posts_cache_key,
    normalize_hot_period,
    public_posts_queryset,
)


class DiscoveryDependencyMixin:
    """发现模块依赖检查混入类"""

    def dependency_unavailable_response(self, exc):
        """返回依赖不可用的错误响应"""
        return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class HotPostsView(DiscoveryDependencyMixin, APIView):
    """热点帖子 API"""

    def get(self, request):
        """获取指定周期内的热门帖子列表"""
        try:
            period = normalize_hot_period(request.query_params.get("period"))
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        cache_key = hot_posts_cache_key(period)
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)

        try:
            post_model = get_post_model()
            now = timezone.now()
            qs = annotate_hot_counts(public_posts_queryset(post_model), post_model)
            since = hot_period_since(period, now=now)
            if since is not None:
                qs = qs.filter(created_at__gte=since)
            candidates = qs.order_by("-created_at")[:100]
            top_posts = attach_hot_scores(candidates, now=now)[:10]
            data = HotPostSerializer(top_posts, many=True).data
        except DiscoveryDependencyUnavailableError as exc:
            return self.dependency_unavailable_response(exc)

        cache.set(cache_key, data, HOT_POSTS_CACHE_TTL)
        return Response(data)


class SearchView(DiscoveryDependencyMixin, generics.GenericAPIView):
    """帖子搜索 API"""

    serializer_class = SearchPostSerializer

    def get(self, request):
        """执行全文搜索并返回结果"""
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response(
                {"detail": "Query parameter q is required and cannot be empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            post_model = get_post_model()
            qs = public_posts_queryset(post_model)
            qs = apply_board_or_category_filter(qs, request.query_params, post_model)
            qs = apply_author_filter(qs, request.query_params, post_model)
            qs = apply_time_filters(qs, request.query_params, post_model)
            qs = annotate_hot_counts(qs, post_model)
            qs = apply_search_backend(qs, query, post_model)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except DiscoveryDependencyUnavailableError as exc:
            return self.dependency_unavailable_response(exc)

        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={"query": query})
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(qs, many=True, context={"query": query})
        return Response(serializer.data)
