# CAMPUS BBS - Project Plan

## Table of Contents

1. [Project Scope](#1-project-scope)
2. [Process Model](#2-process-model)
3. [Timeline & Milestones](#3-timeline--milestones)
4. [Risk Management](#4-risk-management)
5. [Resource Management](#5-resource-management)
6. [Quality Assurance](#6-quality-assurance)
7. [Communication Plan](#7-communication-plan)
8. [Deployment Strategy](#8-deployment-strategy)
9. [Budget & Cost Estimation](#9-budget--cost-estimation)

---

## 1. Project Scope

### 1.1 In-Scope (MVP - Weeks 1-3)

| # | Feature | Acceptance Criteria |
|---|---------|-------------------|
| 1 | **User Registration & Authentication** | Students register with `student_id`, `username`, `password`, `department`, `enrollment_year`. JWT-based login (`access_token` 30 min, `refresh_token` 7 days). Automatic token refresh via Axios interceptor. Logout clears `localStorage`. |
| 2 | **Post CRUD** | Authenticated users create posts with `title`, `body`, optional `category_id`, optional `is_anonymous` flag. Authors can update and delete own posts (`IsAuthorOrReadOnly` permission). Posts ordered by `-created_at`. Paginated at 20 per page. |
| 3 | **Anonymous Posting** | When `is_anonymous=true`, the `POST /api/posts/` endpoint stores `author_id` in the database but the `PostSerializer.to_representation` method returns `author: null` in API responses. Admin retains audit access via Django Admin. |
| 4 | **Like / Unlike Toggle** | `POST /api/posts/{id}/like/` toggles like state. Uses `get_or_create` + delete pattern. `like_count` computed via `Count("likes")` annotation. `is_liked` computed via `Exists` subquery for the authenticated user. |
| 5 | **Category Filtering** | `Category` model with `name`, `slug`, `description`. Posts link to categories via nullable `ForeignKey`. Categories managed through Django Admin. |
| 6 | **Post Detail View** | `GET /api/posts/{id}/` returns full post with author (or null if anonymous), category, `view_count`, `like_count`, `is_liked`, timestamps. Frontend renders `PostDetailView.vue`. |
| 7 | **Responsive SPA Shell（no)** | Vue 3 + Vite + Pinia + Vue Router. `NavBar` with conditional auth links. `PostList` / `PostCard` components. Mobile-first layout with `max-width: 768px` container. |

### 1.2 In-Scope (V1 - Weeks 4-6)

| # | Feature | Acceptance Criteria |
|---|---------|-------------------|
| 1 | **Nested Comments** | `Comment` model with `post` FK, `parent` self-FK for threading. Authenticated users create, edit, delete own comments. Anonymous comment option. Max nesting depth: 3 levels. |
| 2 | **Hot Topics Algorithm** | `hot_score = (like_count * 3 + comment_count * 2 + view_count) / (hours_since_creation + 2) ^ 1.5`. Redis cache with 5-minute TTL. `GET /api/posts/?ordering=hot` query param. |
| 3 | **User Points & Leaderboard** | `PointTransaction` model tracking `user`, `amount`, `reason`, `created_at`. +5 for new post, +2 for comment, +1 for like received. `GET /api/users/leaderboard/` returns top 50 by total points. |
| 4 | **Notification System** | `Notification` model: `recipient`, `sender`, `type` (like, comment, reply, system), `post` FK, `is_read`, `created_at`. `GET /api/notifications/` with unread count. Mark-read endpoint. |
| 5 | **Search** | Full-text search on `Post.title` and `Post.body` via Django ORM `SearchVector` + `SearchRank` (PostgreSQL) or `icontains` fallback (SQLite). `GET /api/posts/?search=keyword`. |

### 1.3 In-Scope (V2 - Weeks 7-12)

| # | Feature | Acceptance Criteria |
|---|---------|-------------------|
| 1 | **Moderation System** | `Report` model: `reporter`, `post`, `reason`, `status` (pending/resolved/dismissed), `created_at`. `BanRecord` model: `user`, `moderator`, `reason`, `expires_at`, `is_active`. Moderator dashboard for reviewing reports and issuing temp/perm bans. |
| 2 | **Campus Pulse** | Real-time word cloud generated from post titles and bodies created in the last 24 hours. Uses jieba for Chinese word segmentation. WebSocket push via Django Channels every 5 minutes. |
| 3 | **Confession Wall** | Dedicated category with forced `is_anonymous=true`. Daily post limit of 3 per user. Time-gated visibility (posts appear after 1-hour delay). Special frontend layout with card-based UI. |
| 4 | **Debate Mode** | `Debate` model extending `Post` with `pro_count`, `con_count`, `deadline`. Users cast one vote (pro/con) per debate. Results visualized as percentage bar. Auto-close after deadline. |
| 5 | **Community Court** | `CourtCase` model: `reported_post`, `accused_user`, `jury_size=7`, `verdict`, `status`. Random jury selection from users with points > 100. 48-hour voting window. Majority verdict applies ban or dismisses case. |
| 6 | **Image Upload** | `PostImage` model with `image` FileField, `post` FK, `order` field. Max 9 images per post, max 5 MB each. Thumbnail generation via Pillow. Storage backend: local dev, S3 production. |
| 7 | **Email Verification** | University email domain whitelist (e.g., `*.edu.cn`). Verification code sent via SMTP. `User.is_email_verified` boolean. Unverified users can browse but not post. |

### 1.4 Out-of-Scope

| # | Item | Rationale |
|---|------|-----------|
| 1 | **Native Mobile App** | Web-first strategy; Progressive Web App (PWA) covers mobile use cases in V2. Native app deferred to post-12-week phase. |
| 2 | **Real-Time Chat / Direct Messaging** | Significant infrastructure complexity (WebSocket scaling, message persistence, E2E encryption). Deferred to post-launch evaluation. |
| 3 | **Third-Party OAuth** | Campus BBS requires university identity verification; generic OAuth (Google, GitHub) undermines trust model. Only university SSO will be considered post-launch. |
| 4 | **Content Recommendation / ML** | Requires training data and ML infrastructure. Hot Topics algorithm serves as initial ranking. ML-based recommendations deferred until sufficient usage data exists (>10k posts). |
| 5 | **Internationalization (i18n)** | Target audience is a single-campus community. Chinese-only UI. i18n support deferred to multi-campus expansion phase. |

### 1.5 Scope Boundaries

- **Access model**: Campus-only. Registration requires a valid `student_id`. V2 adds university email verification (`*.edu.cn` domain whitelist). Public read access is disabled; all API endpoints except `POST /api/auth/register/` and `POST /api/auth/login/` require authentication.
- **Data residency**: All data stored on university-approved infrastructure. No third-party analytics or tracking.
- **Content policy**: Posts are subject to community guidelines. Automated keyword filtering in V1; human moderation in V2.

---

## 2. Process Model

### 2.1 Methodology

**Hybrid Agile (Scrum + Kanban)**

| Aspect | Choice | Justification |
|--------|--------|---------------|
| Framework | Scrum for sprint cadence | 12-week timeline with clear phase gates (MVP/V1/V2) maps naturally to 2-week sprints. |
| Board | Kanban for continuous flow | Small team (3-5 members) benefits from WIP limits rather than rigid sprint commitments. |
| Planning | Sprint-based | Bi-weekly planning sessions align deliverables to the 3-phase scope. |
| Adaptation | Retro-driven | Retrospectives after each sprint allow process adjustment without full methodology changes. |

### 2.2 Sprint Structure

| Sprint | Dates | Phase | Primary Deliverables |
|--------|-------|-------|---------------------|
| Sprint 1 | Week 1-2 | MVP | User model, auth API, JWT, registration, login UI |
| Sprint 2 | Week 3 | MVP | Post CRUD, like toggle, anonymous posting, category, SPA shell |
| Sprint 3 | Week 4-5 | V1 | Comments, hot topics algorithm, search |
| Sprint 4 | Week 6 | V1 | Points system, notifications, leaderboard |
| Sprint 5 | Week 7-8 | V2 | Moderation system, report/ban workflow, email verification |
| Sprint 6 | Week 9-10 | V2 | Campus Pulse, Confession Wall, Debate Mode |
| Sprint 7 | Week 11-12 | V2 | Community Court, image upload, polish, deployment |

### 2.3 Ceremonies

| Ceremony | Cadence | Duration | Format | Owner |
|----------|---------|----------|--------|-------|
| Sprint Planning | Monday of Week 1, 3, 5, 7, 9, 11 | 60 min | Synchronous (Zoom/in-person) | Scrum Master |
| Daily Standup | Every weekday | 15 min | Async (Slack/Discord thread) | Each member posts by 10:00 AM |
| Sprint Review | Friday of Week 2, 4, 6, 8, 10, 12 | 45 min | Live demo to stakeholders | Product Owner |
| Retrospective | Friday of Week 2, 4, 6, 8, 10, 12 (after review) | 30 min | Start/Stop/Continue format | Scrum Master |
| Backlog Refinement | Wednesday of Week 1, 3, 5, 7, 9, 11 | 30 min | Async (GitHub Issues review) | Product Owner |

### 2.4 Workflow (Kanban Board)

```
Backlog -> To Do -> In Progress (WIP: 2 per person) -> Code Review -> Testing -> Done
```

**Column Definitions**:

| Column | Entry Criteria | Exit Criteria | WIP Limit |
|--------|---------------|---------------|-----------|
| Backlog | Issue created with description and acceptance criteria | Prioritized by Product Owner | Unlimited |
| To Do | Sprint-assigned, dependencies resolved | Developer self-assigns | 6 |
| In Progress | Developer starts work, branch created | PR opened, all checks green | 2 per person |
| Code Review | PR opened, CI passes | At least 1 approval, no blocking comments | 4 |
| Testing | Code merged to `develop`, deployed to staging | Manual QA checklist passed, no P0/P1 bugs | 3 |
| Done | Staging-verified | Included in sprint review demo | Unlimited |

### 2.5 Definition of Done (DoD)

A user story is "Done" when **all** of the following are satisfied:

- [ ] Code written and follows project style (PEP 8 for Python, ESLint for JavaScript)
- [ ] Unit tests written and passing (`pytest` backend, `vitest` frontend)
- [ ] Integration tests passing for API endpoints
- [ ] Code reviewed by at least 1 team member (GitHub PR approval)
- [ ] No linting or type errors
- [ ] Deployed to staging environment without errors
- [ ] Manual QA completed against acceptance criteria
- [ ] API documentation updated (if endpoint changed)
- [ ] Database migration file committed (if models changed)

---

## 3. Timeline & Milestones

### 3.1 Gantt Chart (Text Representation)

```
Week:   1    2    3    4    5    6    7    8    9    10   11   12
        |----|----|----|----|----|----|----|----|----|----|----|----|
MVP     [========XXXXX]
  Auth  [====]
  Posts      [====]
  SPA        [====XXXX]
V1                     [==============]
  Comments             [====]
  Hot Topics           [====]
  Search                    [====]
  Points                    [====]
  Notifs                         [====]
V2                                    [========================]
  Moderation                          [========]
  Email Verify                        [====]
  Pulse                                    [====]
  Confession                               [====]
  Debate                                        [====]
  Court                                         [====]
  Images                                             [====]
  Polish                                             [========]
Deploy                                                    [XXXX]
```

Legend: `[====]` = development, `[XXXX]` = testing/stabilization

### 3.2 Milestone Gates

| Milestone | Date | Gate Criteria | Stakeholder Sign-off |
|-----------|------|---------------|---------------------|
| **M1: MVP Complete** | End of Week 3 | Auth + Post CRUD + Like + Anonymous posting + SPA functional. All MVP unit tests passing. Staging deployment operational. | Product Owner demo approval |
| **M2: V1 Feature Freeze** | End of Week 6 | Comments, Hot Topics, Search, Points, Notifications all functional. Performance baseline established (<200ms API p95). | Product Owner + Tech Lead |
| **M3: V2 Alpha** | End of Week 9 | Moderation, Campus Pulse, Confession Wall operational. Email verification enforced. | Product Owner |
| **M4: V2 Beta** | End of Week 11 | All V2 features complete. Community Court, Debate Mode, Image Upload functional. No P0 bugs. | Full team |
| **M5: Production Release** | End of Week 12 | Load testing passed (1000 concurrent users). Security audit completed. Production deployment verified. Rollback procedure tested. | Product Owner + Tech Lead + Ops |

---

## 4. Risk Management

### 4.1 Risk Register

| ID | Risk | Probability | Impact | Score | Mitigation Strategy | Contingency Plan | Owner |
|----|------|-------------|--------|-------|--------------------|--------------------|-------|
| R1 | **Database migration conflicts** during parallel feature development | High | Medium | 6 | Feature branches merge to `develop` daily. Migration files reviewed in every PR. Run `python manage.py migrate --check` in CI. | Squash conflicting migrations and regenerate. Designate one person as migration coordinator per sprint. | Tech Lead |
| R2 | **JWT token security vulnerability** (token theft, replay attacks) | Medium | High | 6 | Short-lived access tokens (30 min). Refresh tokens rotated on use. HTTPS enforced. Tokens stored in `localStorage` (migrate to HttpOnly cookies in V1). | Immediate token revocation via blacklist. Force password reset for affected accounts. Incident response within 2 hours. | Backend Lead |
| R3 | **Hot Topics algorithm gaming** (spam likes/posts to manipulate ranking) | Medium | Medium | 4 | Rate limiting: 10 posts/day, 50 likes/hour per user. Time-decay factor in hot score formula. | Temporary disable hot topics ranking. Manual curation by moderators. Implement IP-based rate limiting as secondary control. | Backend Lead |
| R4 | **Frontend performance degradation** with large post lists | Medium | Medium | 4 | Pagination (20 posts/page). Lazy-loaded route components. Virtual scrolling for feeds > 100 items. | Implement server-side rendering (SSR) with Nuxt.js. Add CDN for static assets. | Frontend Lead |
| R5 | **Scope creep** from V2 feature requests | High | High | 9 | Strict phase gates at M1, M2, M3. New feature requests go to post-12-week backlog. Change requests require Product Owner approval and impact assessment. | Defer lowest-priority V2 feature (Community Court) to post-launch. Reallocate effort to stability and testing. | Product Owner |
| R6 | **Team member unavailability** (illness, academic conflicts) | Medium | High | 6 | Cross-training: each feature has a primary and secondary developer. Documentation in code and PR descriptions. | Redistribute tasks. Reduce sprint velocity. Defer non-critical features to next sprint. | Scrum Master |
| R7 | **Third-party dependency breakage** (Django, Vue, SimpleJWT updates) | Low | Medium | 2 | Pin all dependency versions (`django==5.1`, `vue@3.5.32`). Renovate bot for controlled updates. CI runs full test suite on dependency changes. | Revert to last known working version. File upstream issue. Patch locally if critical. | Tech Lead |

### 4.2 Risk Response Matrix

| Score Range | Response Level | Action |
|-------------|---------------|--------|
| 1-2 | **Accept** | Monitor in sprint retrospectives |
| 3-4 | **Mitigate** | Implement preventive measures within current sprint |
| 5-6 | **Active Management** | Dedicated task in sprint backlog; weekly status check |
| 7-9 | **Escalate** | Immediate team discussion; may require scope or timeline adjustment |

---

## 5. Resource Management

### 5.1 Team Structure

| Role | Responsibilities | Allocation | Required Skills |
|------|-----------------|------------|-----------------|
| **Product Owner** | Backlog prioritization, acceptance criteria, stakeholder communication, sprint review demos | 30% (shared with other duties) | Domain knowledge, UX intuition, communication |
| **Tech Lead / Backend Developer** | Django architecture, API design, database schema, code review, CI/CD setup | 100% | Python, Django 5.1, DRF, PostgreSQL, JWT, Redis |
| **Frontend Developer** | Vue 3 SPA, component library, router/store, responsive design, API integration | 100% | JavaScript, Vue 3, Vite, Pinia, Axios, CSS |
| **Full-Stack Developer** | Feature implementation across stack, testing, documentation | 100% | Python, JavaScript, Django, Vue 3, SQL |
| **Scrum Master** | Sprint ceremonies, impediment removal, process improvement, metrics tracking | 20% (shared with development) | Agile practices, facilitation, conflict resolution |

### 5.2 Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend Framework | Django | 5.1 | Web framework, ORM, admin |
| REST API | Django REST Framework | 3.15.2 | Serializers, viewsets, permissions, pagination |
| Authentication | SimpleJWT | 5.4.0 | JWT token generation, refresh, verification |
| CORS | django-cors-headers | 4.6.0 | Cross-origin request handling for SPA |
| Testing (Backend) | pytest + pytest-django | 8.3.4 / 4.9.0 | Unit and integration testing |
| Frontend Framework | Vue | 3.5.32 | Reactive SPA |
| State Management | Pinia | 3.0.4 | Centralized store (auth, posts) |
| Routing | Vue Router | 4.6.4 | Client-side routing with lazy loading |
| HTTP Client | Axios | 1.15.1 | API communication with interceptors |
| Build Tool | Vite | 8.0.4 | HMR, bundling, dev server |
| Testing (Frontend) | Vitest + @vue/test-utils | 4.1.4 / 2.4.6 | Component and unit testing |
| Database (Dev) | SQLite3 | Built-in | Zero-config development database |
| Database (Prod) | PostgreSQL | 16+ | Production database with full-text search |
| Cache (V1+) | Redis | 7+ | Hot topics cache, session cache, rate limiting |
| WebSocket (V2) | Django Channels | 4+ | Campus Pulse real-time updates |

### 5.3 Development Environment

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Git | Version control | `main` (production), `develop` (integration), `feature/*` (work branches) |
| GitHub | Repository hosting | PR-based workflow, branch protection on `main` and `develop` |
| VS Code | IDE | Shared `.vscode/settings.json` with ESLint, Pylint, Prettier configs |
| Vite Dev Server | Frontend development | `http://localhost:5173`, proxied to Django backend |
| Django Dev Server | Backend development | `http://localhost:8000`, CORS allows `localhost:5173` |

---

## 6. Quality Assurance

### 6.1 Testing Strategy

| Level | Scope | Tool | Target Coverage | Responsibility |
|-------|-------|------|-----------------|---------------|
| **Unit Tests** | Individual functions, model methods, serializer validation | pytest (backend), Vitest (frontend) | 80% line coverage | Developer (author) |
| **Integration Tests** | API endpoint request-response cycles, database interactions | pytest + DRF `APIClient` | All endpoints, all HTTP methods | Developer (author) |
| **Component Tests** | Vue component rendering, user interactions, store integration | Vitest + @vue/test-utils + jsdom | All views and reusable components | Frontend Developer |
| **End-to-End Tests** | Full user flows (register -> login -> post -> like -> logout) | Playwright | 5 critical paths | QA / Full-Stack Developer |
| **Manual QA** | Visual regression, UX validation, edge cases | Checklist per sprint | All new features per sprint | Cross-team peer review |

### 6.2 Test Plan by Phase

**MVP (Weeks 1-3)**:
- `test_models.py`: User creation with `student_id`, uniqueness constraint. Post creation, Like unique_together constraint.
- `test_views.py`: Register (201), duplicate student_id (400). Login (200 with tokens), invalid credentials (401). Post CRUD (201/200/204), unauthorized delete (403). Like toggle (200, `liked: true/false`).
- `PostCard.vue`: Renders title, author, "Anonymous" fallback, like count. Click navigates to detail.
- `auth.js` store: Login sets tokens, fetchProfile populates user, logout clears state.

**V1 (Weeks 4-6)**:
- Comment CRUD, nested reply ordering, max depth enforcement.
- Hot score calculation correctness, Redis cache invalidation.
- Points accrual for post/comment/like, leaderboard ordering.
- Search relevance ranking, empty result handling.

**V2 (Weeks 7-12)**:
- Report submission, moderator review workflow, ban enforcement.
- Email verification flow, domain whitelist rejection.
- Debate voting, deadline enforcement, result calculation.
- Image upload size validation, thumbnail generation.
- End-to-end: full moderation cycle, full debate lifecycle.

### 6.3 Code Quality Gates

| Gate | Tool | Threshold | Enforcement |
|------|------|-----------|-------------|
| Linting (Python) | flake8 / ruff | 0 errors | CI pre-merge check |
| Linting (JavaScript) | ESLint | 0 errors | CI pre-merge check |
| Formatting | Black (Python), Prettier (JS) | 0 diffs | CI pre-merge check |
| Test Coverage | pytest-cov, vitest coverage | >= 80% | CI pre-merge check |
| Security Scan | pip-audit, npm audit | 0 critical/high | Weekly CI job |
| PR Review | GitHub Reviews | >= 1 approval | Branch protection rule |

---

## 7. Communication Plan

### 7.1 Internal Communication

| Channel | Purpose | Frequency | Participants |
|---------|---------|-----------|-------------|
| **Slack/Discord #campus-bbs-dev** | Daily standup, quick questions, blockers | Daily | All team members |
| **Slack/Discord #campus-bbs-alerts** | CI/CD notifications, deployment alerts, error monitoring | Automated | All team members |
| **GitHub Issues** | Feature specs, bug reports, task tracking | Continuous | All team members |
| **GitHub Pull Requests** | Code review, design discussions, implementation feedback | Per feature | Author + 1 reviewer minimum |
| **Zoom/In-Person Sprint Meeting** | Sprint planning, review, retrospective | Bi-weekly | All team members |

### 7.2 Standup Format (Async)

Each team member posts daily by 10:00 AM in `#campus-bbs-dev`:

```
**Yesterday**: [completed tasks with PR links]
**Today**: [planned tasks with issue numbers]
**Blockers**: [any impediments, or "None"]
```

### 7.3 Escalation Path

| Level | Trigger | Action | Response Time |
|-------|---------|--------|---------------|
| L1 | Task blocked for > 4 hours | Post in `#campus-bbs-dev` with details | 2 hours |
| L2 | Blocker unresolved for > 1 day | Tag Tech Lead / Product Owner directly | 4 hours |
| L3 | Sprint deliverables at risk | Emergency sync meeting (15 min) | Same day |
| L4 | Milestone gate at risk | Scope negotiation with Product Owner | 24 hours |

### 7.4 Documentation Standards

| Document | Location | Update Cadence | Owner |
|----------|----------|---------------|-------|
| API Documentation | `docs/api.md` + DRF Browsable API | Every sprint (when endpoints change) | Backend Lead |
| Architecture Decision Records | `docs/adr/` | Per significant decision | Tech Lead |
| Sprint Reports | `docs/sprints/sprint-N.md` | End of each sprint | Scrum Master |
| User Guide | `docs/user-guide.md` | M3 (V2 Alpha) and M5 (Production) | Product Owner |

---

## 8. Deployment Strategy

### 8.1 Environment Architecture

| Environment | Purpose | URL | Database | Deployment Trigger |
|-------------|---------|-----|----------|--------------------|
| **Local Dev** | Individual development | `localhost:5173` (FE) / `localhost:8000` (BE) | SQLite3 | Manual (`python manage.py runserver` / `npm run dev`) |
| **Staging** | Integration testing, QA, sprint demos | `staging.campusbbs.example.com` | PostgreSQL 16 | Auto-deploy on merge to `develop` |
| **Production** | Live user-facing service | `campusbbs.example.com` | PostgreSQL 16 (separate instance) | Manual promotion from staging after milestone gate |

### 8.2 CI/CD Pipeline

```
Push to feature/* branch
    |
    v
[GitHub Actions: CI]
    - Install Python 3.12, Node 20
    - pip install -r requirements.txt
    - npm ci (frontend)
    - Run flake8, ESLint
    - Run pytest with coverage
    - Run vitest with coverage
    - Run npm run build (verify frontend builds)
    - Report coverage to PR comment
    |
    v
PR merged to develop
    |
    v
[GitHub Actions: Deploy Staging]
    - Build frontend: npm run build
    - Collect static files: python manage.py collectstatic
    - Run migrations: python manage.py migrate
    - Deploy to staging server (Docker Compose / systemd)
    - Run smoke tests against staging
    - Notify #campus-bbs-alerts
    |
    v
Manual promotion (milestone gate)
    |
    v
[GitHub Actions: Deploy Production]
    - Same build steps as staging
    - Blue-green deployment swap
    - Run health check
    - Notify #campus-bbs-alerts
    - Tag release: vX.Y.Z
```

### 8.3 Infrastructure

| Component | Technology | Specification |
|-----------|-----------|---------------|
| Application Server | Gunicorn | 4 workers, `--timeout 30` |
| Reverse Proxy | Nginx | SSL termination, static file serving, gzip |
| Process Manager | systemd / Docker Compose | Auto-restart on failure |
| Database | PostgreSQL 16 | 2 vCPU, 4 GB RAM, 50 GB SSD |
| Cache | Redis 7 | 1 GB RAM, persistence disabled (cache-only) |
| Static/Media Storage | Nginx local (dev/staging), S3 (production) | CloudFront CDN for production |
| SSL | Let's Encrypt | Auto-renewal via certbot |
| Monitoring | Sentry (errors) + UptimeRobot (availability) | Alert to `#campus-bbs-alerts` |

### 8.4 Rollback Procedure

1. Identify failure via monitoring alert or manual report.
2. Revert `production` branch to previous tagged release: `git revert` or `git reset` to last stable tag.
3. Redeploy previous Docker image / application artifact.
4. Run database rollback if migration is the cause: `python manage.py migrate <app> <previous_migration>`.
5. Verify health check passes.
6. Post-incident review within 24 hours.

---

## 9. Budget & Cost Estimation

### 9.1 Infrastructure Costs (Monthly)

| Item | Provider | Specification | Monthly Cost (USD) |
|------|----------|--------------|-------------------|
| Application Server | University Server / Cloud VM | 2 vCPU, 4 GB RAM, 60 GB SSD | $20 (cloud) / $0 (university) |
| PostgreSQL Database | Same VM or managed service | Shared instance | $0 (same VM) / $15 (managed) |
| Redis Cache | Same VM | 1 GB allocation | $0 (same VM) |
| Domain Name | University subdomain | `bbs.example.edu.cn` | $0 |
| SSL Certificate | Let's Encrypt | Auto-renewal | $0 |
| S3 Storage (Production media) | AWS S3 / MinIO | 10 GB initial | $0.25 / $0 (self-hosted) |
| CDN | CloudFront / university CDN | 50 GB transfer/month | $5 / $0 |
| Monitoring | Sentry (free tier) + UptimeRobot (free) | 5k events/month, 50 monitors | $0 |
| **Total (cloud)** | | | **$25-40/month** |
| **Total (university infra)** | | | **$0/month** |

### 9.2 Development Tool Costs

| Tool | Cost | Notes |
|------|------|-------|
| GitHub (free tier) | $0 | Public or educational repo |
| Slack/Discord | $0 | Free tier sufficient for team size |
| VS Code | $0 | Open source |
| Figma (design) | $0 | Free tier for <=3 projects |
| GitHub Actions CI | $0 | 2000 min/month free for public repos |

### 9.3 Human Resource Costs (12 Weeks)

| Role | Hours/Week | Weeks | Total Hours | Hourly Rate (Student Project) | Total |
|------|-----------|-------|-------------|-------------------------------|-------|
| Tech Lead / Backend | 20 | 12 | 240 | $0 (course project) | $0 |
| Frontend Developer | 20 | 12 | 240 | $0 (course project) | $0 |
| Full-Stack Developer | 15 | 12 | 180 | $0 (course project) | $0 |
| Product Owner / Scrum Master | 8 | 12 | 96 | $0 (course project) | $0 |
| **Total Effort** | | | **756 person-hours** | | **$0** |

### 9.4 Cost Summary

| Category | 12-Week Total |
|----------|---------------|
| Infrastructure (university server) | $0 |
| Infrastructure (cloud fallback) | $120-480 |
| Development Tools | $0 |
| Human Resources | $0 (academic project) |
| Contingency (15%) | $0-72 |
| **Grand Total** | **$0 - $552** |

---

## Appendix A: Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-04-20 | Project Team | Initial project plan covering all 9 sections |

## Appendix B: Assumptions & Constraints

**Assumptions**:
- Team members are university students contributing 15-20 hours/week alongside coursework.
- University IT provides server access or cloud credit for hosting.
- Target user base is a single campus with < 5,000 registered students.
- Chinese language content; no internationalization required.
- SQLite is acceptable for development; PostgreSQL migration occurs before staging deployment.

**Constraints**:
- 12-week fixed timeline aligned with academic semester.
- Team size: 3-5 members with varying skill levels.
- No dedicated QA or DevOps personnel; responsibilities shared among developers.
- Budget effectively $0 for an academic project; cloud costs absorbed by university or team.
- Must comply with university data governance policies.

## Appendix C: Glossary

| Term | Definition |
|------|-----------|
| **BBS** | Bulletin Board System - an online discussion platform |
| **JWT** | JSON Web Token - a compact, URL-safe token format for authentication |
| **DRF** | Django REST Framework - a toolkit for building Web APIs in Django |
| **SPA** | Single-Page Application - a web app that dynamically rewrites the current page |
| **WIP** | Work In Progress - the number of tasks actively being worked on |
| **DoD** | Definition of Done - criteria that must be met before a task is considered complete |
| **P0/P1** | Priority levels: P0 = critical blocker, P1 = high priority |
| **HMR** | Hot Module Replacement - instant browser updates during development |
| **TTL** | Time To Live - duration before a cached value expires |
| **SSR** | Server-Side Rendering - rendering web pages on the server before sending to the client |
