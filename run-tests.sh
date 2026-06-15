#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "========================================"
echo "  Campus BBS — 全量测试"
echo "========================================"
echo ""

# ---- 前置：确保 PostgreSQL 可用 ----
echo ">>> [pre] 检查 PostgreSQL…"
if command -v pg_isready &>/dev/null && pg_isready -h 127.0.0.1 -p 5432 &>/dev/null; then
    echo "  PostgreSQL 已就绪"
elif command -v docker &>/dev/null; then
    CONTAINER="campus-bbs-db"
    if docker ps --format "{{.Names}}" | grep -qx "$CONTAINER"; then
        echo "  Docker 容器 $CONTAINER 已在运行"
    elif docker ps -a --format "{{.Names}}" | grep -qx "$CONTAINER"; then
        echo "  启动 Docker 容器 $CONTAINER …"
        docker start "$CONTAINER"
    else
        echo "  创建并启动 PostgreSQL 容器 …"
        docker run -d --name "$CONTAINER" \
            -e POSTGRES_DB=campus_bbs \
            -e POSTGRES_USER=postgres \
            -e POSTGRES_PASSWORD=postgres \
            -p 5432:5432 \
            postgres:16
    fi
    for i in $(seq 1 30); do
        if pg_isready -h 127.0.0.1 -p 5432 &>/dev/null; then
            echo "  PostgreSQL 已就绪"
            break
        fi
        sleep 1
    done
    if ! pg_isready -h 127.0.0.1 -p 5432 &>/dev/null; then
        echo "  ERROR: PostgreSQL 未能启动" >&2
        exit 1
    fi
else
    echo "  WARNING: 未找到 pg_isready 或 docker，假定 PostgreSQL 可用" >&2
fi

PYTHON="$ROOT_DIR/backend/venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    PYTHON="python"
fi

echo ""
echo ">>> 1. 后端测试（pytest）"
cd "$ROOT_DIR/backend"
$PYTHON manage.py migrate
$PYTHON -m pytest "$@"
cd "$ROOT_DIR"
echo ""

echo ">>> 2. 前端测试（Vitest）"
cd "$ROOT_DIR/frontend"
npx vitest run
cd "$ROOT_DIR"
echo ""

echo ">>> 3. 后端代码规范检查（ruff）"
cd "$ROOT_DIR/backend"
$PYTHON -m ruff check .
cd "$ROOT_DIR"
echo ""

echo ">>> 4. 前端代码规范检查（ESLint）"
cd "$ROOT_DIR/frontend"
npm run lint
cd "$ROOT_DIR"
echo ""

echo ">>> 5. 后端文档覆盖率检查（interrogate）"
cd "$ROOT_DIR/backend"
$PYTHON -m interrogate --fail-under 65 .
cd "$ROOT_DIR"
echo ""

echo ">>> 6. 前端注释覆盖率检查"
cd "$ROOT_DIR/frontend"
npm run check:comment-coverage
cd "$ROOT_DIR"
echo ""

echo "========================================"
echo "  全部通过!"
echo "========================================"
