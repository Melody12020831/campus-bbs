# Campus BBS Clean MVP

Clean, reviewable rebuild of the Campus BBS MVP.

This repository is scoped to the Week 1-3 MVP in `docs/project_plan.md`. It
replaces a noisy mixed submission with a small, traceable skeleton that can be
reviewed and extended one MVP row at a time.

## Current State

- Status: Gate 4 review.
- Last completed gate: clean backend/frontend skeleton.
- Next gate after review: MVP-1 User Registration & Authentication.
- Target branch for review: `dev` in `xiu-zju/campus-bbs`.
- Source reference: previous work and docs from `/Users/yunxiang/swe_campus_bbs`.
- This clean repo should not bulk-copy generated files or unclear partial code.

## Stack

- Backend: Django + Django REST Framework + SimpleJWT.
- Frontend: Vue 3 + Vite + Pinia + Vue Router.
- API client: Axios.
- Database: SQLite for local development.
- Backend tests: pytest + pytest-django.
- Frontend tests: Vitest + Vue Test Utils.

## MVP Scope

All executable work must map to one of these MVP rows:

| Row | Feature | Required Outcome |
|---|---|---|
| MVP-1 | User Registration & Authentication | Register with student fields, JWT login/refresh, Axios refresh, logout clears localStorage |
| MVP-2 | Post CRUD | Authenticated create, own-post update/delete, newest-first list, 20-per-page pagination |
| MVP-3 | Anonymous Posting | Store real author, return `author: null`, keep admin audit access |
| MVP-4 | Like / Unlike Toggle | Toggle endpoint, `like_count`, `is_liked` |
| MVP-5 | Category Filtering | Category model/admin and nullable post category |
| MVP-6 | Post Detail View | Full detail response and `PostDetailView.vue` |
| MVP-7 | Responsive SPA Shell | Vue shell, NavBar, PostList, PostCard, mobile-first 768px layout |

Anything from V1/V2 is out of scope for this MVP build, including comments,
search, notifications, points, leaderboard, moderation, email verification,
image upload, Redis, WebSockets, and production deployment.

## Clean Rebuild Method

The rebuild follows the rules summarized from `docs/mvp_scope_methodology.md`
and `docs/clean_mvp_rebuild_design.md`:

- Treat the old implementation as a reference, not as code to copy wholesale.
- Keep only docs, concepts, and code that trace to MVP-1 through MVP-7.
- Discard `node_modules`, `dist`, local SQLite DBs, caches, and virtualenvs.
- Make small commits at reviewable checkpoints.
- Stop at human review gates before moving to the next MVP row.

## Audit Summary

`docs/implementation_inventory.md` records the source audit:

- Backend auth needs cleaner endpoint naming, safer settings, and fuller tests.
- Frontend login exists, but registration is missing.
- Post CRUD has partial backend coverage; update/edit flow remains incomplete.
- Anonymous posting exists conceptually and needs dedicated API tests.
- Like toggle exists, but frontend state and count handling need completion.
- Category model/admin exists, but filtering and frontend category UI are missing.
- Post detail exists but lacks the full MVP detail shape.
- Existing build outputs, dependency folders, local DBs, and caches are discarded.

## Review Gates

- Gate 1: design review.
- Gate 2: implementation plan review.
- Gate 3: source audit review.
- Gate 4: skeleton review.
- Gate 5: MVP-1 auth review.
- Gate 6: MVP-2 post CRUD review.
- Gate 7: MVP-3 anonymous posting review.
- Gate 8: MVP-4 like toggle review.
- Gate 9: MVP-5 category filtering review.
- Gate 10: MVP-6 post detail review.
- Gate 11: MVP-7 SPA shell review.
- Gate 12: final traceability and handoff review.

## Verification At Gate 4

Backend:

```bash
cd backend
.venv/bin/python manage.py check
```

Frontend:

```bash
cd frontend
npm run build
```

Both checks passed at Gate 4. No MVP business behavior has been implemented yet.
