from rest_framework.throttling import ScopedRateThrottle


class UserOrAnonScopedRateThrottle(ScopedRateThrottle):
    """Apply scoped throttles per user when authenticated, otherwise per IP."""

    def get_cache_key(self, request, view):
        """生成限流缓存键，认证用户按用户ID，匿名按IP"""
        self.scope = getattr(view, self.scope_attr, None)
        if not self.scope:
            return None

        self.rate = self.get_rate()
        self.num_requests, self.duration = self.parse_rate(self.rate)

        if request.user and request.user.is_authenticated:
            ident = f"user:{request.user.pk}"
        else:
            ident = f"anon:{self.get_ident(request)}"
        return self.cache_format % {"scope": self.scope, "ident": ident}
