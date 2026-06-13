#!/usr/bin/env bash
set -e

echo "========================================"
echo "  Campus BBS — 全量测试"
echo "========================================"
echo ""

echo ">>> 1. 后端测试（pytest）"
cd backend
python manage.py migrate
python -m pytest "$@"
cd ..
echo ""

echo ">>> 2. 前端测试（Vitest）"
cd frontend
npx vitest run
cd ..
echo ""

echo ">>> 3. 后端代码规范检查（ruff）"
cd backend
ruff check .
cd ..
echo ""

echo ">>> 4. 前端代码规范检查（ESLint）"
cd frontend
npm run lint
cd ..
echo ""

echo "========================================"
echo "  全部通过!"
echo "========================================"
