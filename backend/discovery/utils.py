from __future__ import annotations

import math
import re
from datetime import datetime, time, timedelta
from typing import Any

from django.apps import apps
from django.conf import settings
from django.db import connection, models
from django.db.models import Count, Q, Value
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from django.utils.html import escape

HOT_POSTS_DEFAULT_PERIOD = "all"
HOT_POSTS_PERIODS = {
    "week": 7,
    "month": 30,
    "all": None,
}
HOT_POSTS_CACHE_KEY_PREFIX = "discovery:hot_posts:v2"
HOT_POSTS_CACHE_KEY = f"{HOT_POSTS_CACHE_KEY_PREFIX}:{HOT_POSTS_DEFAULT_PERIOD}"
HOT_POSTS_CACHE_TTL = 300


class DiscoveryDependencyUnavailableError(Exception):
    """Raised when M4 dependencies from accounts/posts are not available yet."""


def get_model_or_none(app_label: str, model_name: str):
    """安全获取模型类，不存在时返回 None"""
    try:
        return apps.get_model(app_label, model_name)
    except LookupError:
        return None


def get_post_model():
    """获取帖子模型，不可用时抛出异常"""
    model = get_model_or_none("posts", "Post")
    if model is None:
        raise DiscoveryDependencyUnavailableError(
            "discovery requires posts.Post from M2 before hot/search can query data."
        )
    return model


def model_field_names(model) -> set[str]:
    """获取模型所有字段名（含反向关系）"""
    return {field.name for field in model._meta.get_fields()}


def concrete_field_names(model) -> set[str]:
    """获取模型具体字段名（不含反向关系）"""
    return {field.name for field in model._meta.fields}


def has_concrete_field(model, field_name: str) -> bool:
    """判断模型是否包含指定具体字段"""
    return field_name in concrete_field_names(model)


def require_post_fields(model, required: list[str]) -> None:
    """检查帖子模型是否包含所需字段，缺失则抛异常"""
    missing = [field for field in required if not has_concrete_field(model, field)]
    if missing:
        raise DiscoveryDependencyUnavailableError(
            "posts.Post is missing required M4 fields: " + ", ".join(missing)
        )


def public_posts_queryset(model=None):
    """获取公开帖子的查询集，排除草稿/删除/隐藏状态"""
    model = model or get_post_model()
    require_post_fields(model, ["title", "created_at"])
    qs = model.objects.all()
    fields = concrete_field_names(model)

    if "is_draft" in fields:
        qs = qs.exclude(is_draft=True)
    if "is_deleted" in fields:
        qs = qs.exclude(is_deleted=True)
    if "deleted_at" in fields:
        qs = qs.filter(deleted_at__isnull=True)
    if "status" in fields:
        qs = qs.exclude(status__in=["draft", "deleted", "hidden", "archived"])

    return qs


def find_reverse_relation(post_model, target_model_names: set[str], preferred_names: set[str]):
    """查找目标模型在帖子模型上的反向关系名"""
    for relation in post_model._meta.get_fields():
        if not relation.auto_created or relation.concrete:
            continue
        related_model = getattr(relation, "related_model", None)
        accessor_name = (
            relation.get_accessor_name() if hasattr(relation, "get_accessor_name") else None
        )
        if accessor_name and accessor_name in preferred_names:
            return accessor_name
        if accessor_name and related_model and related_model.__name__ in target_model_names:
            return accessor_name
    return None


def annotate_hot_counts(qs, post_model):
    """为查询集注解点赞数、评论数和浏览量"""
    fields = concrete_field_names(post_model)
    like_relation = find_reverse_relation(post_model, {"Like"}, {"likes", "post_likes"})
    comment_relation = find_reverse_relation(post_model, {"Comment"}, {"comments", "comment_set"})

    annotations: dict[str, Any] = {
        "_discovery_like_count": Count(like_relation, distinct=True) if like_relation else Value(0),
        "_discovery_comment_count": Count(comment_relation, distinct=True)
        if comment_relation
        else Value(0),
        "_discovery_view_count": models.F("view_count") if "view_count" in fields else Value(0),
    }
    return qs.annotate(**annotations)


def hot_score(
    *,
    like_count: int,
    comment_count: int,
    view_count: int,
    created_at,
    now=None,
) -> float:
    """根据点赞/评论/浏览量和发布时间计算热度分数"""
    now = now or timezone.now()
    if created_at is None:
        hours_since_creation = 0.0
    else:
        if timezone.is_naive(created_at) and timezone.is_aware(now):
            created_at = timezone.make_aware(created_at, timezone.get_current_timezone())
        hours_since_creation = max((now - created_at).total_seconds() / 3600.0, 0.0)

    numerator = like_count * 3 + comment_count * 2 + view_count
    return numerator / math.pow(hours_since_creation + 2, 1.5)


def read_count(obj, attr_name: str) -> int:
    """安全读取对象属性并转为整数"""
    value = getattr(obj, attr_name, 0)
    return int(value or 0)


def attach_hot_scores(posts, now=None):
    """为帖子列表附加热度分数并按分数降序排列"""
    now = now or timezone.now()
    scored = []
    for post in posts:
        score = hot_score(
            like_count=read_count(post, "_discovery_like_count"),
            comment_count=read_count(post, "_discovery_comment_count"),
            view_count=read_count(post, "_discovery_view_count"),
            created_at=getattr(post, "created_at", None),
            now=now,
        )
        post._discovery_hot_score = score
        scored.append(post)
    return sorted(scored, key=lambda item: item._discovery_hot_score, reverse=True)


def normalize_hot_period(value: str | None) -> str:
    """规范化热度周期参数，无效时抛出异常"""
    period = (value or HOT_POSTS_DEFAULT_PERIOD).strip().lower()
    if period not in HOT_POSTS_PERIODS:
        valid_periods = ", ".join(HOT_POSTS_PERIODS)
        raise ValueError(f"Invalid hot period: {period}. Valid values are: {valid_periods}.")
    return period


def hot_period_since(period: str, now=None):
    """计算热度周期开始的时间点"""
    days = HOT_POSTS_PERIODS[period]
    if days is None:
        return None
    return (now or timezone.now()) - timedelta(days=days)


def hot_posts_cache_key(period: str) -> str:
    """生成热度帖子的缓存键"""
    return f"{HOT_POSTS_CACHE_KEY_PREFIX}:{period}"


def relation_payload(obj, field_name: str):
    """从对象提取关联数据的基本负载（id, name, slug 等）"""
    related = getattr(obj, field_name, None)
    if related is None:
        return None

    payload = {"id": getattr(related, "id", None)}
    for attr in ("name", "slug", "username", "nickname"):
        if hasattr(related, attr):
            payload[attr] = getattr(related, attr)
    return payload


def author_payload(obj):
    """根据匿名状态提取作者信息的负载"""
    if getattr(obj, "is_anonymous", False):
        return {"anonymous": True, "temp_author_id": getattr(obj, "temp_author_id", None)}
    author = getattr(obj, "author", None)
    if author is None:
        return None
    return {
        "id": getattr(author, "id", None),
        "username": getattr(author, "username", None),
        "nickname": getattr(author, "nickname", None),
    }


def serialize_post(
    obj, *, include_hot_score: bool = False, include_rank: bool = False, query: str = ""
):
    """序列化帖子对象为发现模块的标准输出格式"""
    data = {
        "id": getattr(obj, "id", None),
        "title": getattr(obj, "title", ""),
        "author": author_payload(obj),
        "is_anonymous": getattr(obj, "is_anonymous", False),
        "temp_author_id": getattr(obj, "temp_author_id", None),
        "created_at": getattr(obj, "created_at", None),
        "view_count": read_count(obj, "_discovery_view_count")
        if hasattr(obj, "_discovery_view_count")
        else read_count(obj, "view_count"),
        "like_count": read_count(obj, "_discovery_like_count")
        if hasattr(obj, "_discovery_like_count")
        else read_count(obj, "like_count"),
        "comment_count": read_count(obj, "_discovery_comment_count")
        if hasattr(obj, "_discovery_comment_count")
        else read_count(obj, "comment_count"),
    }

    if hasattr(obj, "board"):
        data["board"] = relation_payload(obj, "board")
    if hasattr(obj, "category"):
        data["category"] = relation_payload(obj, "category")

    if include_hot_score:
        data["hot_score"] = round(float(getattr(obj, "_discovery_hot_score", 0.0)), 6)
    if include_rank:
        rank = getattr(obj, "_discovery_rank", None)
        data["rank"] = float(rank) if rank is not None else search_score(obj, query)
        data["matches"] = post_matches(obj, query)
    return data


def apply_board_or_category_filter(qs, params, post_model):
    """根据 board/category 参数过滤查询集"""
    fields = concrete_field_names(post_model)
    model_fields = model_field_names(post_model)

    if "board" in model_fields:
        value = params.get("board_id") or params.get("board")
        if value:
            return apply_relation_filter(qs, "board", value, force_id=bool(params.get("board_id")))

    if "category" in model_fields:
        value = (
            params.get("category_id")
            or params.get("category")
            or params.get("board_id")
            or params.get("board")
        )
        if value:
            force_id = bool(params.get("category_id") or params.get("board_id"))
            return apply_relation_filter(qs, "category", value, force_id=force_id)

    if any(key in params for key in ("board", "board_id", "category", "category_id")) and not (
        {"board", "category"} & fields
    ):
        raise DiscoveryDependencyUnavailableError(
            "posts.Post has no board/category relation for M4 filtering."
        )
    return qs


def apply_relation_filter(qs, field_name: str, value: str, *, force_id: bool = False):
    """按关联字段过滤，支持 id 或 slug/name 查找"""
    related_model = qs.model._meta.get_field(field_name).remote_field.model
    related_fields = concrete_field_names(related_model)
    if force_id or str(value).isdigit():
        return qs.filter(**{f"{field_name}_id": value})
    if "slug" in related_fields:
        return qs.filter(**{f"{field_name}__slug": value})
    if "name" in related_fields:
        return qs.filter(**{f"{field_name}__name__iexact": value})
    return qs.none()


def apply_author_filter(qs, params, post_model):
    """根据作者参数过滤查询集"""
    model_fields = model_field_names(post_model)
    if "author" not in model_fields:
        if params.get("author") or params.get("author_id"):
            raise DiscoveryDependencyUnavailableError(
                "posts.Post has no author relation for M4 filtering."
            )
        return qs

    value = params.get("author_id") or params.get("author")
    if not value:
        return qs

    if params.get("author_id") or str(value).isdigit():
        return qs.filter(author_id=value)

    user_model = post_model._meta.get_field("author").remote_field.model
    user_fields = concrete_field_names(user_model)
    if "username" in user_fields:
        return qs.filter(author__username=value)
    return qs.none()


def parse_datetime_bound(value: str, *, upper: bool = False):
    """解析日期时间字符串，支持日期自动补全为当天开始/结束"""
    parsed = parse_datetime(value)
    if parsed is None:
        parsed_date = parse_date(value)
        if parsed_date is None:
            raise ValueError(f"Invalid datetime/date value: {value}")
        parsed = datetime.combine(parsed_date, time.max if upper else time.min)

    if settings.USE_TZ and timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


def apply_time_filters(qs, params, post_model):
    """根据 created_after/created_before 参数进行时间过滤"""
    if "created_at" not in concrete_field_names(post_model):
        if params.get("created_after") or params.get("created_before"):
            raise DiscoveryDependencyUnavailableError(
                "posts.Post has no created_at field for M4 time filtering."
            )
        return qs

    if params.get("created_after"):
        qs = qs.filter(created_at__gte=parse_datetime_bound(params["created_after"]))
    if params.get("created_before"):
        qs = qs.filter(created_at__lte=parse_datetime_bound(params["created_before"], upper=True))
    return qs


def apply_search_backend(qs, query: str, post_model):
    """应用全文搜索（PostgreSQL 向量搜索或 fallback icontains）"""
    fields = concrete_field_names(post_model)
    searchable_fields = [field for field in ("title", "body") if field in fields]
    if not searchable_fields:
        raise DiscoveryDependencyUnavailableError(
            "posts.Post is missing title/body fields for M4 search."
        )

    if connection.vendor == "postgresql":
        from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector

        vector = None
        if "title" in searchable_fields:
            vector = SearchVector("title", weight="A")
        if "body" in searchable_fields:
            body_vector = SearchVector("body", weight="B")
            vector = body_vector if vector is None else vector + body_vector
        search_query = SearchQuery(query)
        return (
            qs.annotate(_search=vector, _discovery_rank=SearchRank(vector, search_query))
            .filter(_search=search_query)
            .order_by("-_discovery_rank", "-created_at")
        )

    filters = Q()
    for field in searchable_fields:
        filters |= Q(**{f"{field}__icontains": query})
    return qs.filter(filters).order_by("-created_at")


def search_score(obj, query: str) -> float:
    """计算帖子与搜索查询的匹配分数"""
    if not query:
        return 0.0
    query_lower = query.lower()
    score = 0.0
    title = getattr(obj, "title", "") or ""
    body = getattr(obj, "body", "") or ""
    score += title.lower().count(query_lower) * 2
    score += body.lower().count(query_lower)
    return score


def field_matches(text: str, query: str, field_name: str, *, context: int = 40):
    """查找文本中匹配查询的位置及上下文片段"""
    if not text or not query:
        return []

    matches = []
    for match in re.finditer(re.escape(query), text, flags=re.IGNORECASE):
        start, end = match.span()
        snippet_start = max(start - context, 0)
        snippet_end = min(end + context, len(text))
        matches.append(
            {
                "field": field_name,
                "start": start,
                "end": end,
                "snippet": escape(text[snippet_start:snippet_end]),
            }
        )
    return matches


def post_matches(obj, query: str):
    """获取帖子标题和正文中的搜索匹配信息"""
    matches = []
    matches.extend(field_matches(getattr(obj, "title", "") or "", query, "title"))
    matches.extend(field_matches(getattr(obj, "body", "") or "", query, "body"))
    return matches
