# Clean MVP Rebuild Design

> **For agentic workers:** This is a design spec, not an implementation plan. Do not create `/Users/yunxiang/swe_campus_bbs_clean`, scaffold code, copy files, or implement features until the human owner explicitly approves this spec and a follow-up implementation plan.

**Date:** 2026-04-29

**Source repository:** `/Users/yunxiang/swe_campus_bbs`

**Target clean directory:** `/Users/yunxiang/swe_campus_bbs_clean`

**Primary scope source:** `docs/ready_to_read/project_plan.md`, section `1.1 In-Scope (MVP - Weeks 1-3)`

**Supporting scope method:** `docs/superpowers/mvp-scope-reduction-methodology.md`

---

## 1. Purpose

The current Campus BBS work should be reorganized into a clean MVP project in a new empty directory. The goal is not to keep pushing a noisy 6000+ line mixed submission. The goal is to rebuild a reviewable, well-scoped MVP from the existing docs and architectural direction, while using the current implementation only as a reference.

This design directly responds to the project owner's feedback:

- The previous submission was difficult to review because too much changed at once.
- Some MVP functions are partially implemented but incomplete.
- Login/auth exists on both frontend and backend but needs to be made complete and safer.
- The frontend currently lacks a complete registration path.
- Like/dislike-related work exists but needs to be clarified against the MVP table.
- Before further team division, the project needs a clear inventory of what was done, what is complete, what needs modification, and what should be discarded.
- The accepted stack is now Django + DRF + JWT, Vue 3 + Vite + Pinia + Vue Router, and SQLite for development.

---

## 2. Design Principle

Use a clean rebuild with selective migration.

The old repository is treated as a read-only reference source. The new directory receives only:

- Requirement and process docs needed to explain scope.
- Reimplemented MVP code that maps to the `MVP-1` through `MVP-7` rows.
- Small, reviewable commits or checkpoints.
- Verification evidence for each completed MVP slice.
- A final handoff summary for the project owner.

Do not bulk-copy the existing source tree, `node_modules`, `dist`, local databases, caches, build outputs, or partially completed feature code.

---

## 3. MVP Traceability Anchors

Every retained or rebuilt executable surface must map to one or more rows from the MVP table.

| MVP Row | Feature | Acceptance Anchor |
|---|---|---|
| `MVP-1` | User Registration & Authentication | `student_id`, `username`, `password`, `department`, `enrollment_year`; JWT access and refresh tokens; Axios refresh interceptor; logout clears `localStorage` |
| `MVP-2` | Post CRUD | Authenticated create; own-post update/delete; `IsAuthorOrReadOnly`; `-created_at`; 20-per-page pagination |
| `MVP-3` | Anonymous Posting | Store real `author_id`; return `author: null`; preserve admin audit access |
| `MVP-4` | Like / Unlike Toggle | `POST /api/posts/{id}/like/`; toggle with create/delete behavior; `like_count`; `is_liked` |
| `MVP-5` | Category Filtering | `Category(name, slug, description)`; nullable post category foreign key; admin management |
| `MVP-6` | Post Detail View | `GET /api/posts/{id}/`; author/null, category, `view_count`, `like_count`, `is_liked`, timestamps; `PostDetailView.vue` |
| `MVP-7` | Responsive SPA Shell | Vue 3, Vite, Pinia, Vue Router; `NavBar`; `PostList`; `PostCard`; mobile-first `max-width: 768px` container |

Anything that cannot cite an MVP row must be classified as one of:

- `REFERENCE_ONLY`: useful for understanding, not copied into the clean directory.
- `FUTURE_ROADMAP`: belongs to V1/V2 and stays in docs only.
- `DISCARD`: local artifact, generated output, cache, or confused implementation.

---

## 4. Target Architecture

The clean project keeps the stack accepted by the project owner:

- Backend: Django + Django REST Framework + JWT authentication.
- Frontend: Vue 3 + Vite + Pinia + Vue Router.
- Database: SQLite for local development.
- API client: Axios with token attachment and refresh behavior.

The target directory should have a simple, reviewable structure:

```text
/Users/yunxiang/swe_campus_bbs_clean/
  README.md
  docs/
    project_plan.md
    mvp_traceability.md
    implementation_inventory.md
    owner_handoff_summary.md
  backend/
    manage.py
    requirements.txt
    campus_bbs/
    accounts/
    posts/
    tests/
  frontend/
    package.json
    index.html
    vite.config.js
    src/
      api/
      components/
      router/
      stores/
      views/
```

The exact Django project/app names may be adjusted during implementation planning, but the boundaries should remain:

- `accounts`: user model, registration, authentication-facing serializers/views/tests.
- `posts`: posts, categories, anonymous representation, like toggle, post detail/tests.
- `frontend/src/api`: Axios client and endpoint wrappers.
- `frontend/src/stores`: Pinia stores for auth and posts.
- `frontend/src/views`: route-level views.
- `frontend/src/components`: reusable UI components such as `NavBar`, `PostCard`, and form controls.

---

## 5. Source Repository Audit

Before creating the clean project, the agent must audit the current repository and produce `implementation_inventory.md`.

The audit must answer the project owner's specific concern: what was done, what is complete, what is incomplete, and what should not drive future work.

Required audit table:

```markdown
| Surface | Area | MVP Row | Current Status | Decision | Reason |
|---|---|---|---|---|---|
| Example: login backend | Backend auth | MVP-1 | Partial | Rebuild | Needs complete registration/login/token behavior and tests |
```

Allowed `Current Status` values:

- `Complete`
- `Partial`
- `Missing`
- `Out of scope`
- `Generated artifact`
- `Unknown`

Allowed `Decision` values:

- `Reuse concept`
- `Rewrite cleanly`
- `Keep as documentation`
- `Discard`
- `Investigate before plan`

The audit must explicitly inspect:

- Backend source, settings, URLs, models, serializers, views, permissions, tests, migrations, and dependencies.
- Frontend source, routes, stores, views, components, API client code, tests, and dependencies.
- Generated directories such as `frontend/dist`, `frontend/node_modules`, Python caches, SQLite databases, and pytest caches.
- Existing docs under `docs/ready_to_read`, `docs/specs`, and `docs/superpowers`.

Generated artifacts must not be copied into the clean directory.

---

## 6. Human Review Gates

The rebuild must pause at these points for human approval.

| Gate | Required Output | Approval Needed Before |
|---|---|---|
| Gate 1: Design review | This design spec | Writing the implementation plan |
| Gate 2: Plan review | A detailed implementation plan with tasks and verification commands | Creating or populating the clean directory |
| Gate 3: Audit review | `implementation_inventory.md` showing complete/partial/missing/out-of-scope work | Scaffolding the clean project |
| Gate 4: Skeleton review | Backend/frontend skeleton boots and has no business feature code yet | Implementing MVP rows |
| Gate 5: MVP-1 review | Auth/register/login/logout/token refresh works and is tested | Starting MVP-2 |
| Gate 6: MVP-2 review | Post CRUD works and is tested | Starting MVP-3 |
| Gate 7: MVP-3 review | Anonymous posting behavior works and is tested | Starting MVP-4 |
| Gate 8: MVP-4 review | Like/unlike toggle works and is tested | Starting MVP-5 |
| Gate 9: MVP-5 review | Categories and filtering work and are tested | Starting MVP-6 |
| Gate 10: MVP-6 review | Post detail works and is tested | Starting MVP-7 |
| Gate 11: MVP-7 review | SPA shell is complete and manually checked | Final cleanup and handoff |
| Gate 12: Final review | `owner_handoff_summary.md`, test results, traceability table | Declaring the clean rebuild complete |

At each gate, the agent must provide:

- Files changed.
- MVP rows covered.
- Verification commands run.
- Known limitations or follow-up tasks.
- A clear yes/no request for human approval to continue.

---

## 7. Implementation Strategy

The implementation plan should be written after this spec is approved. It should use small tasks and frequent verification.

Recommended phases:

1. **Preparation**
   - Confirm `/Users/yunxiang/swe_campus_bbs_clean` does not contain work that would be overwritten.
   - Create the target directory only after Gate 2 approval.
   - Copy only approved docs and ignore generated artifacts.

2. **Audit**
   - Produce `docs/implementation_inventory.md`.
   - Classify existing work against `MVP-1` through `MVP-7`.
   - Stop at Gate 3.

3. **Skeleton**
   - Create minimal Django/DRF/JWT backend scaffold.
   - Create minimal Vue/Vite/Pinia/Router frontend scaffold.
   - Configure SQLite for local development.
   - Verify both sides boot.
   - Stop at Gate 4.

4. **MVP slices**
   - Implement one MVP row at a time.
   - Write tests before or alongside each slice.
   - Avoid cross-row feature bundling.
   - Stop after every MVP row for review.

5. **Final handoff**
   - Produce `docs/mvp_traceability.md`.
   - Produce `docs/owner_handoff_summary.md`.
   - Run final backend and frontend verification.
   - Stop at Gate 12.

---

## 8. Quality Bar

Backend quality requirements:

- DRF serializers validate input explicitly.
- JWT settings match the MVP table where possible: access token 30 minutes, refresh token 7 days.
- Authenticated endpoints reject unauthenticated requests.
- Users can edit/delete only their own posts.
- Anonymous posts keep the real author in storage but hide it in API output.
- Like counts and `is_liked` are computed consistently.
- Tests cover happy paths and permission failures.

Frontend quality requirements:

- Login and registration are both available.
- Auth state survives refresh only through the intended token/localStorage behavior.
- Logout clears local auth state and `localStorage`.
- Route guards prevent unauthenticated access to protected pages.
- API errors are surfaced in forms without crashing the SPA.
- Mobile layout stays within the `max-width: 768px` MVP shell.

Reviewability requirements:

- No large mixed commits.
- No generated dependency folders committed.
- No feature outside MVP rows.
- Every final feature links to a row in the MVP traceability table.

---

## 9. Explicit Non-Goals

Do not implement or migrate these in the clean MVP:

- Comments.
- Hot topics.
- Search.
- Points.
- Leaderboard.
- Notifications.
- Moderation/report/ban workflows.
- Email verification.
- Image upload.
- Campus Pulse.
- Confession Wall.
- Debate Mode.
- Community Court.
- WebSockets.
- Redis.
- Production deployment.
- Native mobile app.
- Third-party OAuth.

These may remain in roadmap documentation, but they must not appear as reachable API endpoints, visible frontend routes, or runtime dependencies in the clean MVP.

---

## 10. Expected Deliverables

The clean rebuild is successful when the target directory contains:

- A runnable backend matching `MVP-1` through `MVP-6`.
- A runnable frontend matching `MVP-1`, `MVP-6`, and `MVP-7`, with UI support for post CRUD, anonymous posting, likes, and categories as needed by `MVP-2` through `MVP-5`.
- `docs/implementation_inventory.md`, answering what the previous submission did and how each item was handled.
- `docs/mvp_traceability.md`, mapping code surfaces to `MVP-1` through `MVP-7`.
- `docs/owner_handoff_summary.md`, written for the project owner and future teammates.
- Verification evidence for backend tests, frontend tests/build, and any manual checks.

The old repository should remain available as the source reference and should not be destructively modified as part of the clean rebuild.

---

## 11. Spec Self-Review

- Placeholder scan: no placeholder-only sections remain.
- Internal consistency: target path, source path, MVP row anchors, and review gates are consistent.
- Scope check: this spec covers one rebuild project, split into audit, skeleton, MVP slices, and final handoff.
- Ambiguity check: implementation must pause at the named human review gates before proceeding.

