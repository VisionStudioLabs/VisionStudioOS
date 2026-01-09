#!/usr/bin/env bash
echo "Checking environment..."

command -v git >/dev/null || { echo "❌ git missing"; exit 1; }

if command -v docker >/dev/null; then
  docker --version
else
  echo "⚠️ docker not found (OK for Day 0)"
fi

if command -v node >/dev/null; then
  node -v
elif command -v python >/dev/null; then
  python --version
else
  echo "⚠️ node/python missing (OK for Day 0)"
fi

echo "env ok"
