# MVP Scope Reduction Methodology

> **For agentic workers:** REQUIRED SKILLS: Start with `superpowers:using-superpowers`, then use `superpowers:systematic-debugging` for any failing/unclear behavior, `superpowers:test-driven-development` for behavior changes, and `superpowers:verification-before-completion` before claiming completion. If executing from a written task plan, use `superpowers:subagent-driven-development` when subagents are available, otherwise use `superpowers:executing-plans`.

**Goal:** Reduce this Campus BBS codebase back to the MVP scope defined in `docs/ready_to_read/project_plan.md` section `1.1 In-Scope (MVP - Weeks 1-3)`, without breaking the MVP acceptance criteria.

**Primary constraint:** This is subtraction work. Do not add V1/V2 features, polish, alternate architecture, new product behavior, or broad refactors unless they are necessary to preserve MVP functionality after removing out-of-scope work.

---

## 1. Source Of Truth

Use only this section as the product scope for the cleanup:

- `docs/ready_to_read/project_plan.md`
- Section: `1.1 In-Scope (MVP - Weeks 1-3)`
- Table columns: `#`, `Feature`, `Acceptance Criteria`

The retained MVP feature set must be interpreted row-by-row from that table, not from memory or from later roadmap sections:

| MVP Row | Feature | Scope Anchor |
|---|---|---|
| `MVP-1` | User Registration & Authentication | Registration fields, JWT login lifetimes, Axios refresh interceptor, logout clearing `localStorage` |
| `MVP-2` | Post CRUD | Authenticated create, own-post update/delete, `IsAuthorOrReadOnly`, `-created_at` ordering, 20-per-page pagination |
| `MVP-3` | Anonymous Posting | `is_anonymous=true` stores `author_id`, API returns `author: null`, Django Admin keeps audit access |
| `MVP-4` | Like / Unlike Toggle | `POST /api/posts/{id}/like/`, `get_or_create` + delete toggle, `Count("likes")`, `Exists` for `is_liked` |
| `MVP-5` | Category Filtering | `Category(name, slug, description)`, nullable post `ForeignKey`, Django Admin category management |
| `MVP-6` | Post Detail View | `GET /api/posts/{id}/`, author/null, category, `view_count`, `like_count`, `is_liked`, timestamps, `PostDetailView.vue` |
| `MVP-7` | Responsive SPA Shell | Vue 3, Vite, Pinia, Vue Router, `NavBar`, `PostList`, `PostCard`, mobile-first `max-width: 768px` layout |

When classifying any code, test, route, component, dependency, or setting as `KEEP_MVP`, cite one or more of these row IDs. If no row ID applies, the item is not MVP unless it is `KEEP_PASSIVE`.

Everything from these sections is out of scope for the MVP cleanup unless it is a passive dependency of the MVP:

- `1.2 In-Scope (V1 - Weeks 4-6)`
- `1.3 In-Scope (V2 - Weeks 7-12)`
- Future deployment, moderation, realtime, search, points, notifications, image upload, comments, leaderboard, email verification, reports, bans, debate, court, confession wall, campus pulse, Redis-backed hot topics, WebSocket features, and production-only infrastructure.

Do not delete documentation that describes future phases unless the user explicitly asks. The codebase may keep future roadmap docs, but executable product behavior should match MVP only.

---

## 2. MVP Table Traceability Rules

The cleanup must produce a traceable connection between the codebase and the `1.1 In-Scope (MVP - Weeks 1-3)` table.

For every retained executable surface, record:

| Evidence Field | Required Content |
|---|---|
| File or surface | Exact file path, route, model, component, setting, dependency, or test |
| Classification | `KEEP_MVP`, `REMOVE_POST_MVP`, `KEEP_PASSIVE`, or `UNCLEAR` |
| MVP row link | One or more of `MVP-1` through `MVP-7`, or `N/A` for passive tooling/docs |
| Acceptance criterion phrase | The specific phrase from the MVP table that justifies retention |
| Action | Keep, remove, simplify, or inspect further |

Use this format during inventory:

```markdown
| Surface | Classification | MVP Row | Acceptance Criterion Link | Action |
|---|---|---|---|---|
| `backend/posts/views.py` `PostViewSet` | `KEEP_MVP` | `MVP-2`, `MVP-4`, `MVP-6` | Post CRUD, like toggle, post detail response | Keep and test |
| `frontend/src/views/LeaderboardView.vue` | `REMOVE_POST_MVP` | `N/A` | No MVP table row mentions leaderboard | Remove route and component |
```

Do not accept broad statements such as "auth is MVP" or "posts are MVP" as enough evidence. The agent must connect the retained implementation to the exact acceptance details in the table.

If implementation exceeds the table, trim it to the table boundary. Example: a post list ordered by `-created_at` is `MVP-2`; a post list supporting `?ordering=hot` is V1 and must be removed.

---

## 3. Operating Rules For The Agent

Follow these rules in order:

1. Protect user work.
   - Run `git status --short` first.
   - Treat all existing changes as user-owned unless you made them in the current session.
   - Do not run destructive git commands.

2. Inventory before editing.
   - List implemented backend apps, models, serializers, views, URLs, migrations, tests, frontend routes, stores, views, components, API clients, and dependencies.
   - Classify each item as `KEEP_MVP`, `REMOVE_POST_MVP`, `KEEP_PASSIVE`, or `UNCLEAR`.
   - For every `KEEP_MVP` item, cite the relevant MVP row ID from the table above.

3. Ask only for real ambiguity.
   - If an item clearly belongs to Week 4+ or V2, remove it.
   - If removing it could damage an MVP acceptance criterion, mark it `UNCLEAR` and inspect callers/tests before editing.

4. Remove behavior, not history.
   - Prefer removing routes, UI entry points, models, serializers, service code, tests, and dependencies that expose post-MVP behavior.
   - Do not rewrite commit history.
   - Do not edit `project_plan.md` to hide the existence of future phases.

5. Keep the MVP boring.
   - No new search.
   - No comments.
   - No notifications.
   - No points.
   - No leaderboards.
   - No moderation dashboard.
   - No image upload.
   - No WebSockets.
   - No Redis requirement.
   - No email verification gate.
   - No hot ranking.

6. Verify after every meaningful removal.
   - Run the narrowest relevant backend/frontend tests first.
   - Run full verification at the end.

---

## 4. Initial Commands

Run these commands to understand the repository before any edit:

```bash
git status --short
find . -maxdepth 3 -type f | sort
rg -n "Comment|comments|Notification|Point|Leaderboard|leaderboard|Report|Ban|Moderation|moderator|SearchVector|search|hot|Redis|redis|Channels|WebSocket|websocket|Email|verification|Debate|Court|Confession|Pulse|Image|upload|Pillow|jieba" .
rg -n "urlpatterns|router.register|path\\(|api/" backend frontend
rg -n "createRouter|routes|defineStore|axios|fetch\\(" frontend
```

If a command fails because a directory does not exist, record that fact and continue.

---

## 5. Classification Matrix

Use this table while inspecting files.

| Classification | Meaning | Action |
|---|---|---|
| `KEEP_MVP` | Directly required by a specific row in the Week 1-3 MVP table | Keep, cite row ID, and test |
| `KEEP_PASSIVE` | Tooling/config/docs that does not expose post-MVP product behavior | Keep unless it creates runtime dependency or UI/API surface |
| `REMOVE_POST_MVP` | Implements V1/V2 behavior or exposes it through API/UI/tests | Remove |
| `UNCLEAR` | Shared code whose removal may break MVP behavior | Trace callers, inspect tests, then reclassify |

Expected examples:

| Item | Classification |
|---|---|
| Custom user fields: `student_id`, `department`, `enrollment_year` | `KEEP_MVP` via `MVP-1` |
| JWT register/login/refresh/logout client behavior | `KEEP_MVP` via `MVP-1` |
| Post model with title/body/category/anonymous/view count/timestamps | `KEEP_MVP` via `MVP-2`, `MVP-3`, `MVP-5`, `MVP-6` |
| Category model/admin/filtering | `KEEP_MVP` via `MVP-5` |
| Like model or like toggle endpoint | `KEEP_MVP` via `MVP-4` |
| Comment model/API/UI | `REMOVE_POST_MVP` |
| Hot score, Redis cache, ordering by hot | `REMOVE_POST_MVP` |
| Search endpoint/query UI | `REMOVE_POST_MVP` |
| Points transactions/leaderboard | `REMOVE_POST_MVP` |
| Notifications | `REMOVE_POST_MVP` |
| Reports/bans/moderation dashboard | `REMOVE_POST_MVP` |
| Email verification enforcement | `REMOVE_POST_MVP` |
| Image upload/Pillow/storage backends | `REMOVE_POST_MVP` |
| WebSocket/Django Channels/campus pulse | `REMOVE_POST_MVP` |

---

## 6. Required MVP Acceptance Checklist

After cleanup, these behaviors must still work.

Backend:

- `MVP-1`: `POST /api/auth/register/` accepts `student_id`, `username`, `password`, `department`, `enrollment_year`.
- `MVP-1`: Login returns JWT access and refresh tokens.
- `MVP-1`: Access token lifetime is 30 minutes and refresh token lifetime is 7 days, if this is already configured.
- `MVP-2`: Authenticated users can create posts with `title`, `body`, optional `category_id`, and optional `is_anonymous`.
- `MVP-2`: Authors can update and delete only their own posts.
- `MVP-2`: Posts are ordered by `-created_at`.
- `MVP-2`: Post list is paginated at 20 per page.
- `MVP-3`: Anonymous posts store the real author in the database but API responses return `author: null`.
- `MVP-3`: Django Admin preserves audit access to anonymous post authors.
- `MVP-4`: `POST /api/posts/{id}/like/` toggles like/unlike.
- `MVP-4`: `like_count` is computed from likes and `is_liked` is computed for the authenticated user.
- `MVP-5`: `Category` has `name`, `slug`, and `description`.
- `MVP-5`: Posts link to categories through a nullable foreign key.
- `MVP-5`: Categories exist and can be managed through Django Admin.
- `MVP-6`: `GET /api/posts/{id}/` returns the full MVP post detail shape.

Frontend:

- `MVP-1`: Axios or the existing HTTP client attaches tokens and refreshes when appropriate.
- `MVP-1`: Logout clears local auth state and `localStorage`.
- `MVP-1`: Login and register flows remain usable.
- `MVP-6`: Frontend renders a post detail view equivalent to `PostDetailView.vue`.
- `MVP-7`: Vue 3 + Vite app boots.
- `MVP-7`: Router includes only MVP pages/routes.
- `MVP-7`: Auth state is handled through Pinia or the existing local store pattern.
- `MVP-7`: Navigation shows authenticated/unauthenticated links appropriately.
- `MVP-7`: Post list and post card views remain usable.
- `MVP-7`: Mobile layout remains readable within the intended `max-width: 768px` shell.

---

## 7. Subtraction Workflow

Execute in small passes. Do not remove everything in one edit.

### Pass 1: Backend API Surface

1. Inspect backend URL registration and DRF routers.
2. Remove post-MVP endpoints first.
3. Remove or simplify serializers/viewsets/services that are now unreachable.
4. Keep MVP auth, posts, categories, anonymous posting, likes, and post detail.
5. For every retained endpoint, record its MVP row link:
   - Auth endpoints: `MVP-1`
   - Post list/create/update/delete: `MVP-2`
   - Anonymous create/representation: `MVP-3`
   - Like toggle: `MVP-4`
   - Category filtering/listing if present: `MVP-5`
   - Post detail: `MVP-6`
6. Run backend tests or at least Django checks after the pass.

Suggested verification:

```bash
cd backend
python manage.py check
pytest -q
```

### Pass 2: Backend Data Model

1. Inspect models and migrations.
2. Remove post-MVP models only after their routes and imports are gone.
3. Create migration changes only if this repository is expected to keep migration history runnable.
4. Keep user, post, category, and like data required for MVP.
5. Map retained model fields back to MVP rows:
   - User registration fields: `MVP-1`
   - Post CRUD fields and ownership: `MVP-2`
   - Anonymous author storage: `MVP-3`
   - Like relationship: `MVP-4`
   - Category fields and nullable post relation: `MVP-5`
   - `view_count` and timestamps for detail: `MVP-6`
6. Do not remove `view_count` if post detail already exposes it as MVP.

Suggested verification:

```bash
cd backend
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
pytest -q
```

If migrations are not currently tracked or the project is in scaffold state, document the limitation instead of inventing a migration strategy.

### Pass 3: Frontend Routes And UI

1. Inspect router definitions and navigation.
2. Remove routes/views/components for post-MVP features.
3. Remove links/buttons/tabs that lead to removed functionality.
4. Keep MVP auth, post list, post detail, create/edit post, like toggle, category filter, and responsive shell.
5. Map retained routes/components back to MVP rows:
   - Login/register/logout/token refresh UI or client code: `MVP-1`
   - Post create/edit/delete/list UI: `MVP-2`
   - Anonymous post controls/display: `MVP-3`
   - Like toggle UI: `MVP-4`
   - Category filter UI: `MVP-5`
   - Post detail view: `MVP-6`
   - NavBar, PostList, PostCard, router, Pinia shell, responsive layout: `MVP-7`
6. Remove API client methods for deleted endpoints.

Suggested verification:

```bash
cd frontend
npm run lint
npm run test
npm run build
```

If scripts do not exist, run the closest available scripts from `package.json` and document what was unavailable.

### Pass 4: Dependencies And Settings

1. Remove dependencies used only by deleted post-MVP features.
2. Remove settings for Redis, Channels, Pillow/image processing, email verification, search-only PostgreSQL extensions, and moderation-only packages if they are not used by MVP.
3. Keep dependencies required by Django, DRF, SimpleJWT, CORS, Vue, Vite, Pinia, Vue Router, Axios, tests, and existing MVP tooling.
4. Re-run install/build/test checks after dependency edits.

### Pass 5: Tests And Documentation

1. Delete or rewrite tests that assert post-MVP behavior.
2. Add or retain tests that prove the MVP acceptance checklist.
3. Keep future roadmap docs intact.
4. Add a short cleanup note only if useful, such as `docs/superpowers/mvp-scope-reduction-report.md`, listing removed surfaces and remaining MVP checks.

---

## 8. Prompt To Start Another Session

Use this prompt in the new session:

```text
Use Superpowers. Read docs/superpowers/mvp-scope-reduction-methodology.md and execute it against this repository.

Goal: reduce the Campus BBS implementation back to the MVP scope in docs/ready_to_read/project_plan.md section 1.1 only.

Rules:
- Do subtraction only.
- Do not implement Week 4+ / V1 / V2 features.
- Do not edit project_plan.md to erase future roadmap sections.
- Treat each row of the MVP table as a traceability anchor: MVP-1 through MVP-7.
- For every retained executable surface, cite the MVP row ID and the exact acceptance criterion phrase that justifies it.
- Protect existing user changes; run git status first.
- Inventory and classify files before edits.
- Remove post-MVP API/UI/model/test/dependency surfaces in small passes.
- Verify after each pass and run final backend/frontend checks.
- If subagents are available, use superpowers:subagent-driven-development for independent backend/frontend/dependency cleanup tasks. If not, use superpowers:executing-plans and proceed pass by pass.

Final deliverable:
- Codebase exposes only MVP behavior.
- Tests/checks pass or any unavailable checks are clearly reported.
- Provide a concise list of removed post-MVP surfaces and retained MVP behaviors.
```

---

## 9. Recommended Agent Decomposition

If the platform supports subagents, dispatch only after the initial inventory is complete.

Use independent tasks with non-overlapping ownership:

1. Backend API/model cleanup
   - Owns backend URL routing, serializers, views, models, migrations, backend tests.
   - Must not edit frontend files.
   - Must produce a backend traceability table linking retained backend surfaces to `MVP-1` through `MVP-6`.

2. Frontend route/UI cleanup
   - Owns frontend router, views, components, stores, API client calls, frontend tests.
   - Must not edit backend files.
   - Must produce a frontend traceability table linking retained frontend surfaces to `MVP-1`, `MVP-2`, `MVP-3`, `MVP-4`, `MVP-5`, `MVP-6`, or `MVP-7`.

3. Dependency/config cleanup
   - Owns dependency manifests, settings, environment examples, build/test config.
   - Must coordinate with backend/frontend cleanup results before deleting shared packages.
   - Must classify each retained runtime dependency as required by an MVP row or passive tooling.

Do not dispatch two agents to edit the same files. Require each subagent to report exact files changed and verification commands run.

---

## 10. Completion Criteria

The cleanup is complete only when all of these are true:

- A traceability table exists in the final report or final answer linking retained executable surfaces to MVP table rows.
- No reachable API endpoint implements V1/V2 behavior.
- No visible frontend route or navigation item exposes V1/V2 behavior.
- No runtime dependency is required solely for V1/V2 behavior.
- MVP acceptance checklist still passes by test or manual verification.
- Final verification commands have been run and their results are reported.
- Any remaining post-MVP code is explicitly justified as passive docs, dormant scaffold, or user-approved deferred cleanup.
