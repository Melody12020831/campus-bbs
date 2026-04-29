# Implementation Inventory

Source repository: `/Users/yunxiang/swe_campus_bbs`

Target repository: `/Users/yunxiang/swe_campus_bbs_clean`

Audit date: 2026-04-29

## Purpose

This inventory answers what the previous submission appears to have done, what is complete, what is partial, what is missing, and what should not drive future MVP work. It is written for Gate 3 review before scaffolding the clean backend/frontend project.

## Source Baseline

The current working branch is `test/trigger-claude-review`. Its visible working tree contains untracked docs, local database/cache files, and frontend generated/dependency directories, but not the backend/frontend source files needed for implementation review.

The local `dev` branch contains the merged source tree referenced by the project owner's feedback. This audit therefore separates current working-tree artifacts from `dev` branch implementation findings.

## Classification Values

Current Status: `Complete`, `Partial`, `Missing`, `Out of scope`, `Generated artifact`, `Unknown`

Decision: `Reuse concept`, `Rewrite cleanly`, `Keep as documentation`, `Discard`, `Investigate before plan`

## Inventory

| Surface | Area | MVP Row | Current Status | Decision | Reason |
|---|---|---|---|---|---|
| `docs/ready_to_read/project_plan.md` | Requirements | MVP-1..MVP-7 | Complete | Keep as documentation | This is the accepted MVP source of truth and defines the row-level scope. |
| `docs/superpowers/mvp-scope-reduction-methodology.md` | Process | MVP-1..MVP-7 | Complete | Keep as documentation | Provides row-level traceability rules for the clean rebuild. |
| `docs/superpowers/specs/2026-04-29-clean-mvp-rebuild-design.md` | Process | MVP-1..MVP-7 | Complete | Keep as documentation | Approved clean rebuild design with human review gates. |
| `docs/superpowers/plans/2026-04-29-clean-mvp-rebuild-implementation-plan.md` | Process | MVP-1..MVP-7 | Complete | Keep as documentation | Approved execution plan for this clean rebuild. |
| `backend/db.sqlite3` | Local data | N/A | Generated artifact | Discard | Local database state must not seed the clean project. |
| `backend/.pytest_cache/` | Test cache | N/A | Generated artifact | Discard | Cache output must not be copied. |
| `backend/__pycache__/` | Python cache | N/A | Generated artifact | Discard | Runtime cache must not be copied. |
| `frontend/dist/` | Frontend build output | N/A | Generated artifact | Discard | Build output must be regenerated from source. |
| `frontend/node_modules/` | Dependencies | N/A | Generated artifact | Discard | Dependencies must be installed from package manifests. |
| `README.md` in current working tree | Project overview | N/A | Unknown | Investigate before plan | File appears encoding-corrupted when read in this session; do not copy until encoding/content is verified. |
| `git-workflow.md` | Workflow docs | N/A | Unknown | Keep as documentation | May be useful process reference, but not needed to scaffold the clean MVP. |
| `dev:backend/accounts/models.py` | Backend auth model | MVP-1 | Partial | Reuse concept | Custom `User` already has `student_id`, `department`, and `enrollment_year`; should be reimplemented cleanly with tests. |
| `dev:backend/accounts/serializers.py` | Backend auth serializers | MVP-1 | Partial | Rewrite cleanly | Register serializer covers MVP fields and password confirmation, but clean rebuild should make response shape and validation explicit. |
| `dev:backend/accounts/views.py` | Backend auth views | MVP-1 | Partial | Rewrite cleanly | Register and profile views exist; clean rebuild should expose the planned profile URL and verify permissions. |
| `dev:backend/accounts/urls.py` | Backend auth routing | MVP-1 | Partial | Rewrite cleanly | Register/login/refresh/profile routes exist, but profile path is `/me/` while the clean plan uses `/profile/`; choose one clean API and document it. |
| `dev:backend/config/settings.py` | Backend settings | MVP-1, MVP-2, MVP-7 | Partial | Reuse concept | DRF, CORS, SimpleJWT, pagination, SQLite, and 30m/7d token lifetimes are present; clean rebuild should avoid hardcoded secret leakage and set authenticated default access deliberately. |
| `dev:backend/accounts/tests/test_models.py` | Backend auth tests | MVP-1 | Partial | Reuse concept | Tests cover student ID fields and uniqueness; clean rebuild needs more complete auth API/security behavior. |
| `dev:backend/accounts/tests/test_views.py` | Backend auth API tests | MVP-1 | Partial | Reuse concept | Tests cover register/login/profile basics; clean rebuild should cover duplicate username/student ID and final endpoint names. |
| `dev:backend/posts/models.py` | Backend posts data model | MVP-2, MVP-3, MVP-4, MVP-5, MVP-6 | Partial | Reuse concept | Models include Category, Post, Like and core MVP fields; clean rebuild should verify constraints, migrations, and admin behavior. |
| `dev:backend/posts/serializers.py` | Backend post serialization | MVP-2, MVP-3, MVP-4, MVP-5, MVP-6 | Partial | Reuse concept | Serializer hides author for anonymous posts and exposes category/likes; CategorySerializer omits `description`, and final shape should be tested. |
| `dev:backend/posts/views.py` | Backend post API | MVP-2, MVP-4, MVP-6 | Partial | Rewrite cleanly | ViewSet supports CRUD and like toggle, but uses `IsAuthenticatedOrReadOnly` despite project scope saying most APIs require auth; like response lacks count/state details. |
| `dev:backend/posts/admin.py` | Backend admin | MVP-3, MVP-5 | Partial | Reuse concept | Category/Post/Like admin exists and preserves author audit access; clean rebuild should verify admin registration in tests where practical. |
| `dev:backend/posts/tests/test_models.py` | Backend post model tests | MVP-2, MVP-3, MVP-5 | Partial | Reuse concept | Tests cover category uniqueness, post creation, and anonymous flag; clean rebuild needs API-level category filtering and anonymous serialization tests. |
| `dev:backend/posts/tests/test_views.py` | Backend post API tests | MVP-2, MVP-3, MVP-4, MVP-6 | Partial | Reuse concept | Tests cover list/create/detail/delete/like basics; missing update, pagination size, ordering assertion, category filtering, detailed like count, and anonymous permission edge cases. |
| `dev:backend/requirements.txt` | Backend dependencies | MVP-1..MVP-6 | Complete | Reuse concept | Dependency set matches accepted backend stack and tests. |
| `dev:frontend/package.json` | Frontend dependencies | MVP-1, MVP-7 | Partial | Reuse concept | Dependencies match accepted frontend stack; missing `test` script even though Vitest is installed. |
| `dev:frontend/src/api/client.js` | Frontend API client | MVP-1 | Partial | Reuse concept | Axios token attachment and refresh interceptor exist; clean rebuild should avoid hard redirect side effects in tests and make logout behavior consistent. |
| `dev:frontend/src/stores/auth.js` | Frontend auth store | MVP-1, MVP-7 | Partial | Rewrite cleanly | Login/fetch/logout/init exist; no register action and `isAuthenticated` depends only on loaded user, not token bootstrap state. |
| `dev:frontend/src/views/LoginView.vue` | Frontend login | MVP-1 | Partial | Reuse concept | Login UI exists; registration UI is missing, matching project owner's feedback. |
| `dev:frontend/src/views/RegisterView.vue` | Frontend registration | MVP-1 | Missing | Rewrite cleanly | MVP requires student registration; no registration view exists on dev branch. |
| `dev:frontend/src/router/index.js` | Frontend routing | MVP-1, MVP-6, MVP-7 | Partial | Rewrite cleanly | Routes include home/login/detail/create/profile; no register route, edit route, or robust route guard. |
| `dev:frontend/src/components/NavBar.vue` | Frontend navigation | MVP-1, MVP-7 | Partial | Rewrite cleanly | Conditional links exist but unauthenticated nav only shows login, not register. |
| `dev:frontend/src/components/PostList.vue` | Frontend post list | MVP-2, MVP-7 | Partial | Reuse concept | Fetches paginated results and renders cards, but has no pagination controls/error handling/category filter. |
| `dev:frontend/src/components/PostCard.vue` | Frontend post card | MVP-3, MVP-4, MVP-6, MVP-7 | Partial | Reuse concept | Shows title, author fallback, date, like count, and links to detail; category and like interaction are missing. |
| `dev:frontend/src/views/CreatePostView.vue` | Frontend create post | MVP-2, MVP-3 | Partial | Reuse concept | Create form supports title/body/anonymous; category selection and error handling are missing. |
| `dev:frontend/src/views/EditPostView.vue` | Frontend edit post | MVP-2 | Missing | Rewrite cleanly | MVP authors must update their posts; no edit view exists. |
| `dev:frontend/src/views/PostDetailView.vue` | Frontend post detail | MVP-4, MVP-6 | Partial | Rewrite cleanly | Detail loads title/body/author/date, but omits category, view count, like count, like state, and like action. |
| `dev:frontend/src/views/ProfileView.vue` | Frontend profile | N/A | Partial | Discard for MVP unless needed for nav | Profile is not in the MVP table; keep only if needed as passive auth display, otherwise defer. |
| `dev:frontend/src/App.vue` | Frontend SPA shell | MVP-7 | Partial | Reuse concept | Provides NavBar and `max-width: 768px` container; clean rebuild should verify responsive layout. |
| `dev:frontend/src/main.js` | Frontend bootstrapping | MVP-7 | Partial | Reuse concept | Vue, Pinia, Router bootstrapping exists; clean rebuild can reuse the concept. |
| V1/V2 features in `docs/ready_to_read/requirements_analysis.md` | Future roadmap | N/A | Out of scope | Keep as documentation | Comments, notifications, reports, points, hot topics, Redis, WebSockets, image upload, and moderation appear in requirements docs but must not become reachable MVP behavior. |

## Summary For Project Owner Feedback

- Backend auth is partially implemented on `dev`: custom user, registration, JWT login/refresh, and profile exist. It needs clean endpoint naming, explicit permission policy, safer settings, and fuller tests.
- Frontend auth is incomplete: login exists, but registration is missing and NavBar does not expose a register option.
- Post CRUD exists in backend in partial form. It needs update/edit coverage, stricter access policy, pagination/order assertions, and a frontend edit path.
- Anonymous posting exists conceptually in backend serializer and create UI. It needs dedicated tests proving stored author is preserved while API output hides it.
- Like toggle exists in backend but is minimal. It should return or refresh enough state for `like_count` and `is_liked` on list/detail UI.
- Category model/admin exists, but category filtering and frontend category selection/filtering are incomplete.
- Post detail exists but is incomplete against MVP-6: category, `view_count`, `like_count`, `is_liked`, and like interaction need to be shown.
- SPA shell exists as a useful concept, but needs register link, complete MVP routes, error states, and responsive verification.
- Generated artifacts and local state are present in the current working tree and must not be copied.

## Gate 3 Recommendation

Proceed to scaffold the clean project only after human review of this inventory. The clean rebuild should reuse concepts from `dev` but rewrite implementation in the target directory with tests and MVP row traceability instead of copying files wholesale.
