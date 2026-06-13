# Backend High-Concurrency Plan

## Target

This branch targets a pragmatic production launch for a single-campus BBS with
100 concurrent online users.

Primary service-level goals:

| Path | Target |
|---|---|
| Post list | p95 < 1s |
| Post detail | p95 < 1s |
| Search | p95 < 2s |
| Hot posts | p95 < 500ms when cached |
| Login/token refresh | p95 < 500ms |
| Error rate | < 1% during the 100-user load test |

The 1000-concurrent-user target mentioned in `docs/project_plan.md` is treated
as a future stretch goal, not the first production gate.

## Phase 1: Baseline Hardening

Implemented in `feat/backend-high-conc`.

1. Runtime configuration
   - `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and
     `CSRF_TRUSTED_ORIGINS` are environment-driven.
   - PostgreSQL persistent connections are enabled through `CONN_MAX_AGE`.
   - `STATIC_ROOT` is configured for production `collectstatic`.

2. Cache readiness
   - `REDIS_URL` enables `django-redis` as the Django cache backend.
   - Local development still falls back to `LocMemCache`.
   - Discovery hot posts already use cache keys and a 5-minute TTL.

3. Rate limiting
   - Global anonymous/user throttles are enabled.
   - Write-heavy endpoints use stricter scoped throttles:
     registration, profile update, password change, post/comment writes,
     image upload, likes, favorites, follows, reports, and notification read
     mutations.

4. Query and pagination hardening
   - User post lists are paginated and reuse `PostListSerializer`.
   - User detail counts are computed with queryset annotations instead of
     separate per-field count queries.
   - Post detail prefetches comments and serializes the comment tree from the
     prefetched in-memory set.
   - Post detail increments `view_count` atomically while keeping prefetched
     comments available.

5. Database indexes
   - Public post list/order index.
   - Hot ordering helper index.
   - Comment thread index.
   - Favorite/follow user list indexes.
   - Report status/target indexes.

## Phase 2: Load-Test-Driven Tuning

Run after Phase 1 is deployed to a VM with PostgreSQL and Redis.

1. Add a Locust or k6 script for:
   - Login.
   - Post list.
   - Post detail.
   - Comment creation.
   - Like toggle.
   - Search.
   - Notifications.

2. Use this load ramp:
   - 25 users for 3 minutes.
   - 50 users for 5 minutes.
   - 100 users for 10 minutes.

3. Record:
   - p50/p95/p99 latency.
   - Error rate.
   - Requests per second.
   - PostgreSQL connection count.
   - PostgreSQL slow queries.
   - Redis hit/miss behavior for hot posts.

4. Acceptance:
   - 100 concurrent users complete the 10-minute run.
   - p95 targets in this document are met.
   - No endpoint has sustained 5xx errors.
   - Database connections remain below the configured PostgreSQL limit.

## Phase 3: Async and Cache Expansion

Do this only if Phase 2 shows write-path or derived-data bottlenecks.

1. Move side effects to Celery:
   - Notification fan-out.
   - Reputation point settlement.
   - Hot topic recalculation.
   - Email or image processing tasks.

2. Expand Redis cache:
   - Board list.
   - Hot posts by period.
   - User unread notification count.
   - Optional post detail cache for anonymous/public readers.

3. Add explicit cache invalidation:
   - Post create/update/delete invalidates board and hot caches.
   - Comment create/delete invalidates post detail and hot caches.
   - Like/favorite toggles invalidate hot caches.
   - Notification read/write invalidates unread count.

## Production Runtime Baseline

Recommended first VM setup:

| Component | Baseline |
|---|---|
| Reverse proxy | Nginx with TLS, gzip, static/media serving |
| Backend | Gunicorn, 3-4 workers on a 2 vCPU VM |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Static files | `collectstatic` to `STATIC_ROOT`, served by Nginx |
| Media files | Local Nginx media for course demo, object storage later |

Required environment variables:

```bash
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=bbs.example.edu.cn,<server-ip>
CORS_ALLOWED_ORIGINS=https://bbs.example.edu.cn
CSRF_TRUSTED_ORIGINS=https://bbs.example.edu.cn
DB_NAME=campus_bbs
DB_USER=campus_bbs
DB_PASSWORD=<secret>
DB_HOST=postgres
DB_PORT=5432
REDIS_URL=redis://redis:6379/1
DRF_USER_THROTTLE_RATE=120/minute
DRF_ANON_THROTTLE_RATE=60/minute
DRF_WRITE_THROTTLE_RATE=30/minute
DRF_UPLOAD_THROTTLE_RATE=10/minute
DRF_LOGIN_THROTTLE_RATE=5/minute
```

## Remaining Risks

- Search still depends on PostgreSQL full-text search at runtime; Chinese search
  quality may need tokenizer-specific work later.
- Like counts are still computed by counting the like table after each toggle.
  This is acceptable for 100 concurrent users, but cached/counter-field counts
  should be evaluated if like traffic becomes dominant.
- Notification creation is still synchronous. If comment/like writes dominate
  the load test, move notification creation to Celery in Phase 3.
