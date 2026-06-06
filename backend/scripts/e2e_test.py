#!/usr/bin/env python3
"""
===========================================================================
校园 BBS 端到端（E2E）功能测试 & 演示脚本
===========================================================================

使用方法:
  1. 启动服务端:  python manage.py runserver 0.0.0.0:8000
  2. 运行本脚本:  python scripts/e2e_test.py [--base-url http://localhost:8000]

  确保已执行: python manage.py migrate && python manage.py seed_boards

依赖: pip install requests

===========================================================================
手动演示步骤（可按顺序逐条用 curl 测试，用于演示/验收）
===========================================================================

# ── 0. 环境准备 ──────────────────────────────────────────────
# 确保已安装 requests:
#   pip install requests
# 确保已迁移数据库并预置板块:
#   python manage.py migrate
#   python manage.py seed_boards


# ── 1. 注册两个用户 ──────────────────────────────────────────
# 普通用户 user_a（学号 2024001）
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"student_id":"2024001","username":"user_a","password":"test123456","password_confirm":"test123456","department":"计算机学院","enrollment_year":2024}'
# 预期: {"code":0,"message":"注册成功","data":{...}}

curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"student_id":"2024002","username":"user_b","password":"test123456","password_confirm":"test123456","department":"数学学院","enrollment_year":2024}'
# 预期: {"code":0,"message":"注册成功","data":{...}}

# 管理员用户 admin（学号 ADMIN001）
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"student_id":"ADMIN001","username":"admin","password":"admin123456","password_confirm":"admin123456","department":"管理员","enrollment_year":2023}'

# 将 admin 提升为管理员（需要到 Django shell 中执行）
# python manage.py shell -c "from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='admin'); u.role='admin'; u.is_staff=True; u.save()"


# ── 2. 登录 user_a ───────────────────────────────────────────
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"2024001","password":"test123456"}'
# 预期: {"code":0,"message":"登录成功","data":{"access":"...","refresh":"..."}}
# 记下 access_token 作为后续请求的 Authorization: Bearer <token>


# ── 3. 查看板块列表 ──────────────────────────────────────────
curl http://localhost:8000/api/posts/boards/
# 预期: 返回板块列表（由 seed_boards 预先创建）


# ── 4. 发帖 ──────────────────────────────────────────────────
curl -X POST http://localhost:8000/api/posts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"title":"我的第一篇帖子","body":"这是帖子的正文内容，测试发帖功能。","board_id":1}'
# 预期: {"code":0,"message":"ok","data":{...}} 包含 post.id


# ── 5. 查看帖子详情 ──────────────────────────────────────────
curl http://localhost:8000/api/posts/1/ \
  -H "Authorization: Bearer <access_token>"
# 预期: 返回帖子详情，包含 comments 列表


# ── 6. 评论帖子 ──────────────────────────────────────────────
curl -X POST http://localhost:8000/api/posts/1/comments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"body":"这是一条测试评论"}'
# 预期: {"code":0,"message":"ok","data":{...}}


# ── 7. 点赞帖子 ──────────────────────────────────────────────
curl -X POST http://localhost:8000/api/interactions/like/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"target_type":"post","target_id":1}'
# 预期: {"code":0,"message":"点赞成功","data":{"liked":true,"like_count":1}}


# ── 8. 搜索帖子 ──────────────────────────────────────────────
curl "http://localhost:8000/api/discovery/search/?q=第一篇"
# 预期: 返回包含"第一篇"的搜索结果


# ── 9. 查看通知 ──────────────────────────────────────────────
curl http://localhost:8000/api/interactions/notifications/ \
  -H "Authorization: Bearer <access_token>"
# 预期: 返回通知列表


# ── 10. 查看积分 ─────────────────────────────────────────────
curl http://localhost:8000/api/reputation/history/ \
  -H "Authorization: Bearer <access_token>"
# 预期: 返回积分流水（发帖和评论应已产生积分）


# ── 11. 查看积分排行榜 ──────────────────────────────────────
curl http://localhost:8000/api/reputation/leaderboard/
# 预期: 返回排行榜


# ── 12. 管理员操作（需先提权 admin）─────────────────────────
# 登录 admin
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"ADMIN001","password":"admin123456"}'

# 获取用户列表
curl http://localhost:8000/api/admin/users/ \
  -H "Authorization: Bearer <admin_token>"

# 变更用户角色
curl -X PATCH http://localhost:8000/api/admin/users/2/role/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin_token>" \
  -d '{"role":"moderator"}'

# 封禁用户
curl -X POST http://localhost:8000/api/admin/users/2/ban/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin_token>" \
  -d '{"reason":"违规发言","expires_at":"2027-12-31T23:59:59Z"}'

# 置顶帖子
curl -X PATCH http://localhost:8000/api/admin/posts/1/pin/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin_token>" \
  -d '{"is_pinned":true}'

# 查看统计概览
curl http://localhost:8000/api/admin/stats/overview/ \
  -H "Authorization: Bearer <admin_token>"

# 查看审计日志
curl http://localhost:8000/api/admin/audit-logs/ \
  -H "Authorization: Bearer <admin_token>"

===========================================================================
"""

import argparse
import sys
from urllib.parse import urljoin

import requests


BASE_URL = "http://localhost:8000"


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


class BbsE2ETest:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.s = requests.Session()
        self.s.headers["Content-Type"] = "application/json"
        self.results = []

    def _url(self, path: str) -> str:
        return urljoin(self.base_url + "/", path.lstrip("/"))

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = self._url(path)
        kwargs.setdefault("timeout", 10)
        resp = self.s.request(method, url, **kwargs)
        return resp

    def step(self, title: str, method: str, path: str, expect_code: int = 200, expect_msg_substr: str = None, **kwargs):
        """执行一步并断言结果"""
        try:
            resp = self._request(method, path, **kwargs)
            ok = resp.status_code == expect_code
            detail = ""
            if not ok:
                detail = f" → 期望 {expect_code}，实际 {resp.status_code}"
                if resp.text:
                    detail += f"\n        响应: {resp.text[:200]}"
            else:
                try:
                    data = resp.json()
                    msg = data.get('message', '') if isinstance(data, dict) else ''
                    detail = f" → {msg}" if msg else ""
                    if expect_msg_substr:
                        if expect_msg_substr in str(data):
                            detail += " ✓"
                        else:
                            ok = False
                            detail += f" ✗ 未包含预期文本「{expect_msg_substr}」"
                except Exception:
                    detail = f" → (非 JSON 响应: {resp.text[:100]})"

            status_icon = "✓" if ok else "✗"
            print(f"  [{status_icon}] {title}{detail}")
            self.results.append((title, ok))
            if not ok:
                return None
            return resp.json()
        except requests.ConnectionError:
            print(f"  [✗] {title} → 连接失败，请确保服务端已启动")
            self.results.append((title, False))
            return None
        except Exception as e:
            print(f"  [✗] {title} → 异常: {e}")
            self.results.append((title, False))
            return None

    def run(self):
        print("=" * 60)
        print("  校园 BBS 端到端功能测试")
        print("=" * 60)
        print()

        # ── 准备数据 ──────────────────────────────────────
        # 用户A（普通用户）
        USER_A = {
            "student_id": "2024001",
            "username": "user_a",
            "password": "test123456",
            "password_confirm": "test123456",
            "department": "计算机学院",
            "enrollment_year": 2024,
        }
        # 用户B（普通用户，用于互赞等）
        USER_B = {
            "student_id": "2024002",
            "username": "user_b",
            "password": "test123456",
            "password_confirm": "test123456",
            "department": "数学学院",
            "enrollment_year": 2024,
        }
        # 管理员
        ADMIN = {
            "student_id": "ADMIN001",
            "username": "admin",
            "password": "admin123456",
            "password_confirm": "admin123456",
            "department": "管理员",
            "enrollment_year": 2023,
        }

        # ── 1. 注册用户A ──────────────────────────────────
        print("\n>>> 1. 用户注册")
        r1 = self.step("注册用户A", "POST", "/api/auth/register/",
                        json=USER_A, expect_code=201)
        if not r1:
            print("\n⚠  注册失败，无法继续。")
            self._summary()
            return

        r2 = self.step("注册用户B", "POST", "/api/auth/register/",
                        json=USER_B, expect_code=201)

        r3 = self.step("注册管理员", "POST", "/api/auth/register/",
                        json=ADMIN, expect_code=201)

        # ── 2. 登录用户A ──────────────────────────────────
        print("\n>>> 2. 用户登录")
        r4 = self.step("登录用户A", "POST", "/api/auth/login/",
                        json={"username": USER_A["student_id"], "password": USER_A["password"]},
                        expect_msg_substr="登录成功")
        if not r4:
            print("\n⚠  登录失败，无法继续。")
            self._summary()
            return
        token_a = r4["data"]["access"]
        user_a_id = r1["data"]["id"] if r1 else None

        # 登录用户B
        r5 = self.step("登录用户B", "POST", "/api/auth/login/",
                        json={"username": USER_B["student_id"], "password": USER_B["password"]},
                        expect_msg_substr="登录成功")
        token_b = r5["data"]["access"] if r5 else None

        # ── 3. 登录管理员 & 提权 ──────────────────────────
        r6 = self.step("登录管理员", "POST", "/api/auth/login/",
                        json={"username": ADMIN["student_id"], "password": ADMIN["password"]},
                        expect_msg_substr="登录成功")
        token_admin = r6["data"]["access"] if r6 else None

        print("\n>>> 3. 管理员提权")
        # 计算 project_dir（必须先于 try 块，供 except 分支使用）
        import os as _os
        import sys as _sys
        _script_dir = _os.path.dirname(_os.path.abspath(__file__))
        _project_dir = _os.path.dirname(_script_dir)
        import subprocess as _subprocess

        elevate_ok = False
        try:
            import django
            _os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campus_bbs.settings")
            if _project_dir not in _sys.path:
                _sys.path.insert(0, _project_dir)
            django.setup()
            from django.contrib.auth import get_user_model
            User = get_user_model()
            u = User.objects.get(username='admin')
            u.role = 'admin'
            u.is_staff = True
            u.save()
            print(f"  [✓] 管理员提权成功: {u.username} role={u.role} is_staff={u.is_staff}")
            elevate_ok = True
        except Exception as e:
            # 如果直接 ORM 失败，尝试通过 subprocess + manage.py shell
            try:
                result = _subprocess.run(
                    [_sys.executable, "manage.py", "shell", "-c",
                     "from django.contrib.auth import get_user_model; "
                     "u=get_user_model().objects.get(username='admin'); "
                     "u.role='admin'; u.is_staff=True; u.save(); "
                     "print(f'OK: role={u.role} is_staff={u.is_staff}')"],
                    capture_output=True, text=True, timeout=10,
                    cwd=_project_dir,
                )
                if result.returncode == 0:
                    print(f"  [✓] 管理员提权成功 (subprocess): {result.stdout.strip()}")
                    elevate_ok = True
                else:
                    print(f"  [✗] 管理员提权失败: {result.stderr.strip()}")
            except Exception as e2:
                print(f"  [✗] 提权异常: {e2}")
            if not elevate_ok:
                print("      请手动执行:\n      python manage.py shell -c \"from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='admin'); u.role='admin'; u.is_staff=True; u.save()\"")

        # ── 4. 查看板块列表 ──────────────────────────────
        print("\n>>> 4. 板块 & 帖子")
        r_boards = self.step("获取板块列表", "GET", "/api/posts/boards/")
        board_id = None
        if r_boards and isinstance(r_boards.get("data"), list) and len(r_boards["data"]) > 0:
            board_id = r_boards["data"][0]["id"]
            print(f"        使用板块 ID: {board_id}")
        else:
            # fallback: 尝试从 paginated data 中取
            if r_boards and isinstance(r_boards.get("data"), dict) and r_boards["data"].get("results"):
                board_id = r_boards["data"]["results"][0]["id"]
                print(f"        使用板块 ID (分页): {board_id}")
            else:
                board_id = 1
                print(f"        未获取到板块，默认使用 ID: {board_id}")

        # ── 5. 用户A发帖 ─────────────────────────────────
        self.s.headers["Authorization"] = f"Bearer {token_a}"
        r_post = self.step("用户A发布帖子", "POST", "/api/posts/", expect_code=201,
                           json={"title": "我的第一篇帖子",
                                 "body": "这是帖子的正文内容，测试发帖功能。".ljust(30, "。"),
                                 "board_id": board_id})
        post_id = r_post["data"]["id"] if r_post else None

        # ── 6. 查看帖子详情 ──────────────────────────────
        if post_id:
            self.step("查看帖子详情", "GET", f"/api/posts/{post_id}/")
        else:
            print("  [✗] 跳过查看帖子详情（发帖失败）")
            self.results.append(("查看帖子详情", False))

        # ── 7. 用户A评论自己的帖子 ──────────────────────
        if post_id:
            r_comment = self.step("用户A评论帖子", "POST", f"/api/posts/{post_id}/comments/",
                                  expect_code=201,
                                  json={"body": "这是一条测试评论"})
            comment_id = r_comment["data"]["id"] if r_comment else None
        else:
            comment_id = None

        # ── 8. 用户B评论帖子 ────────────────────────────
        if post_id and token_b:
            self.s.headers["Authorization"] = f"Bearer {token_b}"
            self.step("用户B评论帖子", "POST", f"/api/posts/{post_id}/comments/",
                      expect_code=201,
                      json={"body": "用户B的评论，好帖！"})
            # 恢复 token_a
            self.s.headers["Authorization"] = f"Bearer {token_a}"

        # ── 9. 用户A点赞帖子 ────────────────────────────
        self.s.headers["Authorization"] = f"Bearer {token_a}"
        if post_id:
            self.step("用户A点赞帖子", "POST", "/api/interactions/like/",
                      json={"target_type": "post", "target_id": post_id},
                      expect_msg_substr="点赞成功")

        # ── 10. 用户A收藏帖子 ────────────────────────────
        if post_id:
            self.step("用户A收藏帖子", "POST", f"/api/interactions/favorites/",
                      expect_code=201,
                      json={"post": post_id})

        # ── 11. 搜索帖子 ─────────────────────────────────
        print("\n>>> 5. 搜索与发现")
        self.step("搜索帖子（关键词: 第一篇）", "GET", "/api/discovery/search/?q=第一篇")

        # ── 12. 查看热门帖子 ─────────────────────────────
        self.step("查看热门帖子", "GET", "/api/discovery/hot/")

        # ── 13. 查看通知 ─────────────────────────────────
        print("\n>>> 6. 通知")
        self.s.headers["Authorization"] = f"Bearer {token_b}"
        self.step("用户B查看通知", "GET", "/api/interactions/notifications/")
        self.s.headers["Authorization"] = f"Bearer {token_a}"

        # ── 14. 查看积分 ─────────────────────────────────
        print("\n>>> 7. 积分系统")
        self.step("用户A查看积分流水", "GET", "/api/reputation/history/")
        self.s.headers["Authorization"] = f"Bearer {token_b}"
        self.step("用户B查看积分流水", "GET", "/api/reputation/history/")

        # 排行榜（无需认证）
        self.s.headers.pop("Authorization", None)
        self.step("查看积分排行榜", "GET", "/api/reputation/leaderboard/")
        self.s.headers["Authorization"] = f"Bearer {token_a}"

        # ── 15. 管理员操作 ──────────────────────────────
        print("\n>>> 8. 管理员（M5）功能")
        self.s.headers["Authorization"] = f"Bearer {token_admin}"

        # 用户管理
        self.step("管理员获取用户列表", "GET", "/api/admin/users/")
        if user_a_id:
            self.step("管理员查看用户详情", "GET", f"/api/admin/users/{user_a_id}/")
            self.step("管理员变更用户B角色为版主", "PATCH", f"/api/admin/users/{user_a_id}/role/",
                      json={"role": "moderator"})

        # 内容管理
        if post_id:
            self.step("管理员查看帖子列表", "GET", "/api/admin/posts/")
            self.step("管理员置顶帖子", "PATCH", f"/api/admin/posts/{post_id}/pin/",
                      json={"is_pinned": True})
            self.step("管理员加精帖子", "PATCH", f"/api/admin/posts/{post_id}/feature/",
                      json={"is_featured": True})

            # 评论管理
            self.step("管理员查看评论列表", "GET", "/api/admin/comments/")

        # 板块管理
        self.step("管理员查看板块列表", "GET", "/api/admin/boards/")

        # 统计
        self.step("管理员查看数据概览", "GET", "/api/admin/stats/overview/")
        self.step("管理员查看每日统计", "GET", "/api/admin/stats/daily/?days=3")
        self.step("管理员查看活跃用户", "GET", "/api/admin/stats/active-users/")

        # 审计日志
        self.step("管理员查看审计日志", "GET", "/api/admin/audit-logs/")

        # ── 总结 ─────────────────────────────────────────
        self._summary()

    def _summary(self):
        print()
        print("=" * 60)
        total = len(self.results)
        passed = sum(1 for _, ok in self.results if ok)
        failed = total - passed
        print(f"  测试结果: {passed}/{total} 通过", end="")
        if failed:
            print(f", {failed} 失败:")
            for title, ok in self.results:
                if not ok:
                    print(f"    ✗ {title}")
        else:
            print()
        print("=" * 60)
        if failed:
            sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="校园 BBS E2E 测试脚本")
    parser.add_argument("--base-url", default=BASE_URL, help=f"服务端地址 (默认 {BASE_URL})")
    args = parser.parse_args()

    test = BbsE2ETest(args.base_url)
    test.run()


if __name__ == "__main__":
    main()
